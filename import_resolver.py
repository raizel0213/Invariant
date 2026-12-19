"""Static import relationships under a single conventional Python import root."""
import ast
from collections import defaultdict
from io import BytesIO
from pathlib import PurePosixPath
import sys
import tokenize


def included(path):
    return path.endswith('.py') and not any(
        part.startswith('.') or part in ('venv', 'node_modules', '__pycache__')
        for part in path.split('/'))


def decode_sources(blobs):
    files, errors = {}, {}
    for path, blob in sorted(blobs.items()):
        try:
            encoding, _ = tokenize.detect_encoding(BytesIO(blob).readline)
            files[path] = blob.decode(encoding)
        except (SyntaxError, UnicodeError, LookupError, ValueError) as exc:
            files[path] = blob.decode('utf8', errors='replace')
            errors[path] = str(exc)
    return files, errors


def module_index(files, prefix):
    """Index dotted names only when every enclosing directory is a package."""
    names = defaultdict(list)
    packages = {}
    for path in sorted(files):
        if not path.startswith(prefix):
            continue
        parts = path[len(prefix):-3].split('/')
        if not all(part.isidentifier() for part in parts):
            continue
        if any(prefix + '/'.join(parts[:i]) + '/__init__.py' not in files
               for i in range(1, len(parts))):
            continue
        packages[path] = parts[:-1]
        if parts[-1] == '__init__':
            parts.pop()
        if parts:
            names['.'.join(parts)].append(path)
    return names, packages


class Resolver:
    def __init__(self, files, source_root):
        auto = source_root is None
        if auto:
            source_root = ('src' if 'src/__init__.py' not in files
                           and any(p.startswith('src/') for p in files) else '.')
        root = PurePosixPath(source_root)
        if root.is_absolute() or '..' in root.parts:
            raise ValueError('use a source root inside the project')
        self.root = str(root)
        prefix = self.root + '/' if root.parts else ''
        self.names, self.packages = module_index(files, prefix)
        if not auto and not any(p.startswith(prefix) for p in files):
            raise ValueError(f'no Python files under --source-root {root}')
        self.ambiguous = {name for name, paths in self.names.items() if len(paths) > 1}
        if auto and prefix:
            outer, _ = module_index(files, '')
            self.ambiguous.update(outer.keys() & self.names.keys())
        self.local = {name.split('.')[0] for name in self.names}
        self.namespaces = {p[len(prefix):].split('/')[0] for p in files
                           if p.startswith(prefix) and '/' in p[len(prefix):]} - self.local
        self.edges = {p: set() for p in sorted(files)}
        self.records = []
        self.external = set()
        self.warnings = []

    def record(self, category, target, line, statement=''):
        self.records.append(dict(source=self.path, target=target, line=line,
                                 statement=statement, category=category))
        if category in ('absolute local', 'relative local'):
            if target != self.path:
                self.edges[self.path].add(target)
        elif category == 'external candidate':
            self.external.add(target.split('.')[0])
        elif category != 'stdlib':
            self.warnings.append(f'{self.path}:{line} · {category} · {target}')

    def resolve(self, name, node, statement, relative=False):
        parts = name.split('.')
        if any('.'.join(parts[:i]) in self.ambiguous for i in range(1, len(parts)+1)):
            self.record('ambiguous', name, node.lineno, statement)
        elif name in self.names:
            target = self.names[name][0]
            self.record('relative local' if relative else 'absolute local',
                        target, node.lineno, statement)
            return target.endswith('/__init__.py')
        elif relative:
            self.record('unresolved relative', name, node.lineno, statement)
        elif parts[0] in self.local:
            self.record('unresolved local', name, node.lineno, statement)
        elif parts[0] in self.namespaces:
            self.record('unsupported namespace', name, node.lineno, statement)
        elif parts[0] in sys.stdlib_module_names:
            self.record('stdlib', name, node.lineno, statement)
        else:
            self.record('external candidate', name, node.lineno, statement)
        return False

    def from_import(self, node, statement):
        base = node.module or ''
        if node.level:
            package = self.packages.get(self.path, [])
            if node.level > len(package):
                self.record('unresolved relative', '.' * node.level + base, node.lineno, statement)
                return
            parent = package[:len(package) - node.level + 1]
            base = '.'.join(parent + ([base] if base else []))
        # An explicit base is a dependency even when the imported name is a symbol.
        package_base = not node.module or self.resolve(base, node, statement, bool(node.level))
        for item in node.names:
            child = base + '.' + item.name
            if item.name == '*':
                if not node.module:
                    self.resolve(base, node, statement, True)
                self.record('star', base, node.lineno, statement)
            elif package_base and (not node.module or child in self.names):
                self.resolve(child, node, statement, bool(node.level))

    def scan(self, path, body, error):
        self.path = path
        if error:
            self.record('parse error', error, 1)
            return
        try:
            tree = ast.parse(body, filename=path)
        except (SyntaxError, ValueError, RecursionError) as exc:
            self.record('parse error', getattr(exc, 'msg', str(exc)), getattr(exc, 'lineno', 1) or 1)
            return
        nodes = sorted((n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom, ast.Call))),
                       key=lambda n: (n.lineno, n.col_offset))
        # AST columns are UTF-8 byte offsets. Split once even for import-heavy files.
        lines = body.encode().splitlines(keepends=True)
        libraries = {'importlib'}
        functions = {'__import__'}
        for node in nodes:
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id in functions:
                    self.record('dynamic', fn.id, node.lineno)
                elif (isinstance(fn, ast.Attribute) and fn.attr == 'import_module'
                      and isinstance(fn.value, ast.Name) and fn.value.id in libraries):
                    self.record('dynamic', fn.value.id + '.import_module', node.lineno)
                continue
            segment = lines[node.lineno-1:node.end_lineno]
            segment[-1] = segment[-1][:node.end_col_offset]
            segment[0] = segment[0][node.col_offset:]
            statement = b''.join(segment).decode()
            if isinstance(node, ast.Import):
                for item in node.names:
                    if item.name == 'importlib':
                        libraries.add(item.asname or item.name)
                    self.resolve(item.name, node, statement)
            else:
                if not node.level and node.module == 'importlib':
                    functions.update(item.asname or item.name for item in node.names
                                     if item.name == 'import_module')
                self.from_import(node, statement)


def resolve_imports(files, source_root=None, errors=None):
    resolver = Resolver(files, source_root)
    for path in sorted(files):
        resolver.scan(path, files[path], (errors or {}).get(path))
    return dict(edges={p: sorted(v) for p, v in resolver.edges.items()},
                external=sorted(resolver.external), warnings=sorted(set(resolver.warnings)),
                imports=resolver.records, source_root=resolver.root)
