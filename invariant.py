"""Build an offline report without importing project code."""
import base64
import argparse
import ast
from collections import Counter
from decimal import Decimal
import difflib
import json
from pathlib import Path
import subprocess
import sys

HOME = Path(__file__).resolve().parent


def number(v):
    if type(v) not in (int, float) or not Decimal(str(v)).is_finite():
        raise ValueError("finite number required")
    return Decimal(str(v))


def evaluate(data):
    rows = data['rows']
    if not isinstance(rows, list) or not rows or not data['checks']:
        raise ValueError("empty capture")
    results = []
    for spec in data['checks']:
        rule = spec['rule']
        field = spec.get('field')
        note = []
        if rule == 'filter':
            keys = [r['id'] for r in rows]
            if len(set(keys)) != len(keys) or not all(isinstance(k, str) for k in keys):
                raise ValueError("filter requires unique string IDs")
            def matches(r):
                if not all(r[k] == v for k, v in spec['where'].items()):
                    return False
                if 'below' in spec:
                    a, b = spec['below']
                    return number(r[a]) < number(r[b])
                return True
            expected = [r['id'] for r in rows if matches(r)]
            actual = spec['actual']
            if not isinstance(actual, list) or not all(isinstance(i, str) for i in actual):
                raise ValueError("actual must contain string IDs")
            for title, left, right in [('Unexpected', actual, expected), ('Missing', expected, actual)]:
                delta = list((Counter(left)-Counter(right)).elements())
                if delta:
                    note.append(title + ' · ' + ', '.join(delta))
            x, y = len(expected), len(actual)
        elif rule == 'sum':
            fields = spec['fields']
            if not fields:
                raise ValueError("missing fields")
            total = Decimal(0)
            for row in rows:
                product = Decimal(1)
                for k in fields:
                    product *= number(row[k])
                total += product
            x, y = str(total), str(number(spec['actual']))
            if total != Decimal(y):
                note.append('Captured total differs from the sum of row products.')
        elif rule in ('unique', 'range'):
            if rule == 'unique':
                bad = [str(k) for k, n in Counter(r[field] for r in rows).items() if n > 1]
            else:
                if not {'min','max'}.intersection(spec):
                    raise ValueError("range requires min or max")
                bad = [str(r.get('id', i)) for i, r in enumerate(rows)
                       if ('min' in spec and number(r[field]) < number(spec['min']))
                       or ('max' in spec and number(r[field]) > number(spec['max']))]
            x, y = 0, len(bad)
            if bad:
                note.append('Violations · ' + ', '.join(bad))
        else:
            raise ValueError('unknown rule ' + str(rule))
        results.append(dict(name=spec['name'], module=spec['module'], rule=rule,
                            expected=x, actual=y, notes=note, ok=not note, spec=spec))
    return results


def graph(files):
    names = {p[:-3].removesuffix('/__init__').replace('/', '.'): p for p in files}
    edges = {}
    external = set()
    warnings = []
    for path, body in files.items():
        refs = set()
        for node in ast.walk(ast.parse(body, filename=path)):
            if isinstance(node, ast.Import):
                refs.update(n.name for n in node.names)
            if isinstance(node, ast.ImportFrom):
                if node.level:
                    warnings.append(path + ' · relative import skipped')
                    continue
                refs.add(node.module)
                refs.update(node.module+'.'+n.name for n in node.names
                            if node.module+'.'+n.name in names)
        edges[path] = sorted({names[n] for n in refs if n in names} - {path})
        external.update(n.split('.')[0] for n in refs if n not in names
                        and n.split('.')[0] not in sys.stdlib_module_names)
    return edges, sorted(external), sorted(set(warnings))


def affected(edges, changes):
    found = set(changes)
    while True:
        before = len(found)
        found.update(k for k, v in edges.items() if found.intersection(v))
        if len(found) == before:
            return sorted(found)


def working_capture(root):
    path = root / 'checks.json'
    if path.is_symlink():
        raise ValueError('refusing to read a symlink')
    if path.exists() and not path.is_file():
        raise ValueError('expected a regular file')
    try:
        return path.read_text(encoding='utf8')
    except FileNotFoundError:
        return None


def evidence(read_capture, files):
    """Keep capture errors local to the snapshot, separate from source errors."""
    try:
        capture = read_capture()
        if capture is None:
            return dict(evidence='Missing', reason='No checks.json at the source root.',
                        rows=[], results=[])
        data = json.loads(capture)
        json.dumps(data, allow_nan=False)
        if not isinstance(data, dict):
            raise ValueError('expected a JSON object with rows and checks')
        for key in ('rows', 'checks'):
            if not isinstance(data[key], list) or not all(isinstance(v, dict) for v in data[key]):
                raise ValueError(f'{key} must be a list of objects')
        results = evaluate(data)
        for r in results:
            if r['module'] not in files:
                raise ValueError('unknown check module '+str(r['module']))
        return dict(evidence='Recorded', reason='', rows=data['rows'], results=results)
    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError,
            OSError, subprocess.CalledProcessError, RecursionError) as error:
        detail = f'missing field {error}' if isinstance(error, KeyError) else str(error)
        return dict(evidence='Invalid', reason=f'checks.json — {detail}',
                    rows=[], results=[])


def analyze(root, refs):
    def git(*args):
        return subprocess.check_output(['git', '-C', root, *args]).decode()
    if not root.is_dir():
        raise ValueError(f'choose a Python source directory: {root}')
    history = []
    old = {}
    for ref in refs:
        if ref == 'working':
            files = {p.relative_to(root).as_posix(): p.read_text(encoding='utf8')
                     for p in root.rglob('*.py') if not p.is_symlink() and p.is_file()
                     and not any(s.startswith('.') or s in ('venv','node_modules','__pycache__')
                                 for s in p.relative_to(root).parts)}
            def read_capture():
                return working_capture(root)
            sha, title = 'working', 'Working tree'
        else:
            commit = git('rev-parse','--verify','--end-of-options',ref+'^{commit}').strip()
            prefix = git('rev-parse','--show-prefix').strip()
            paths = {}
            for entry in git('ls-tree', '-rz', commit, '--', '.').split('\0'):
                if entry:
                    meta, path = entry.split('\t', 1)
                    paths[path] = meta.split()[0]
            def read(p):
                return git('cat-file','blob',commit+':'+prefix+p)
            files = {p: read(p) for p, mode in paths.items()
                     if mode.startswith('100') and p.endswith('.py')}

            def read_capture():
                if 'checks.json' not in paths:
                    return None
                if not paths['checks.json'].startswith('100'):
                    raise ValueError('expected a regular file')
                return read('checks.json')

            sha, title = commit[:8], git('log','-1','--no-show-signature','--format=%s',commit).strip()
        if not files:
            raise ValueError(f'{ref}: no Python modules under {root}')
        edges, external, warnings = graph(files)
        observation = evidence(read_capture, files)
        changed = sorted(p for p in files.keys() | old.keys()
                         if old and old.get(p) != files.get(p))
        diff = {p:'\n'.join(difflib.unified_diff(old.get(p,'').splitlines(),
                    files.get(p,'').splitlines(), 'before/'+p, 'after/'+p, lineterm=''))
                for p in changed}
        impact = set(affected(edges, changed))
        if history:
            impact.update(affected(history[-1]['edges'], changed))
        history.append(dict(sha=sha, ref=ref, title=title, edges=edges, external=external,
                            warnings=warnings, changed=changed,
                            affected=sorted(impact), diff=diff, **observation))
        old = files
    return history


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', nargs='?', type=Path)
    p.add_argument('--refs', nargs='+', help='Git revisions in chronological order or working')
    p.add_argument('-o', default='Invariant.html')
    p.add_argument('--strict', action='store_true', help='require final checks.json (2 if absent, 1 if checks fail)')
    args = p.parse_args()
    refs = args.refs or (['working'] if args.root else ['demo-base','demo-broken','demo-fixed'])
    root = (args.root or HOME/'sample').resolve()
    history = analyze(root, refs)
    payload = json.dumps(dict(name=root.name if args.root else 'Roastery', runs=history,
                             initial=1 if not args.root and not args.refs else len(history)-1),
                         allow_nan=False).replace('<',r'\u003c')
    out = Path(args.o)
    if out.suffix.lower() != '.html' or out.is_symlink():
        raise ValueError('choose an HTML output path')
    template = (HOME/'view.html.in').read_text(encoding='utf8')
    css = []
    for weight in (400, 700):
        font = base64.b64encode((HOME/f'fonts/Inter-{weight}.woff').read_bytes()).decode()
        css.append(f'@font-face{{font-family:Inter;font-weight:{weight};src:url(data:font/woff;base64,{font}) format("woff")}}')
    license_text = (HOME/'fonts/OFL.txt').read_text(encoding='utf8')
    template = template.replace('<style>', '<style>\n/*' + license_text + '*/\n' + '\n'.join(css))
    out.write_text(template.replace('/*DATA*/', "JSON.parse("+json.dumps(payload)+")"), encoding='utf8')
    for h in history:
        if h['results']:
            failed = sum(not c['ok'] for c in h['results'])
            print(h['ref'], len(h['edges']), 'modules,', failed, 'failed checks')
        else:
            print(h['ref'], len(h['edges']), 'modules, Structural Analysis —',
                  h['evidence'] + ':', h['reason'],
                  file=sys.stderr if h['evidence'] == 'Invalid' else sys.stdout)
    final = history[-1]
    if any(h['evidence'] == 'Invalid' for h in history):
        return 2
    if args.strict and final['evidence'] == 'Missing':
        print(final['ref'], 'Missing checks.json required by --strict', file=sys.stderr)
        return 2
    return int(args.strict and any(not c['ok'] for c in final['results']))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, TypeError, KeyError, OSError, SyntaxError, subprocess.CalledProcessError, ArithmeticError) as error:
        print('Cannot build report:', error, file=sys.stderr)
        sys.exit(2)
