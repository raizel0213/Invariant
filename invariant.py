"""Build an offline report without importing project code."""
import base64
import argparse
from collections import Counter
from decimal import Decimal
import difflib
from io import BytesIO
from tempfile import NamedTemporaryFile
from impact import compare, trace
import json
from pathlib import Path
import subprocess
import sys

from import_resolver import decode_sources, included, resolve_imports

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
    result = resolve_imports(files)
    return result['edges'], result['external'], result['warnings']


def affected(edges, changes):
    return sorted(trace(edges, changes)['distance'])


def read_blobs(root, ids):
    """Request exact blob IDs in one Git process, independent of path syntax."""
    if not ids:
        return {}
    raw = subprocess.check_output(['git', '-C', root, 'cat-file', '--batch'],
                                  input=('\n'.join(ids)+'\n').encode())
    stream = BytesIO(raw)
    blobs = {}
    for oid in ids:
        header = stream.readline().split()
        if len(header) != 3 or header[1] != b'blob' or header[0].decode() != oid:
            raise ValueError(f'cannot read source blob {oid}')
        blobs[oid] = stream.read(int(header[2]))
        if stream.read(1) != b'\n':
            raise ValueError('incomplete Git output')
    return blobs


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


def analyze(root, refs, source_root=None):
    def git_bytes(*args):
        return subprocess.check_output(['git', '-C', root, *args])

    def git(*args):
        return git_bytes(*args).decode()
    if not root.is_dir():
        raise ValueError(f'choose a Python source directory: {root}')
    history = []
    old = {}
    for ref in refs:
        if ref == 'working':
            blobs = {p.relative_to(root).as_posix(): p.read_bytes()
                     for p in root.rglob('*.py') if not p.is_symlink() and p.is_file()
                     and included(p.relative_to(root).as_posix())}
            def read_capture():
                return working_capture(root)
            sha, title = 'working', 'Working tree'
        else:
            commit = git('rev-parse','--verify','--end-of-options',ref+'^{commit}').strip()
            paths = {}
            for entry in git('ls-tree', '-rz', commit, '--', '.').split('\0'):
                if entry:
                    meta, path = entry.split('\t', 1)
                    mode, _, oid = meta.split()
                    if mode.startswith('100') and included(path):
                        paths[path] = oid
            contents = read_blobs(root, sorted(set(paths.values())))
            blobs = {path: contents[oid] for path, oid in paths.items()}

            def read_capture():
                info = git('ls-tree', '-z', commit, '--', 'checks.json')
                if not info:
                    return None
                if not info.startswith('100'):
                    raise ValueError('expected a regular file')
                return git('cat-file', 'blob', info.split()[2])

            sha, title = commit[:8], git('log','-1','--no-show-signature','--format=%s',commit).strip()
        files, errors = decode_sources(blobs)
        if not files and len(refs) == 1:
            raise ValueError(f'{ref}: no Python modules under {root}')
        analysis = resolve_imports(files, source_root, errors)
        observation = evidence(read_capture, files)
        changed = sorted(p for p in files.keys() | old.keys()
                         if history and old.get(p) != files.get(p))
        diff = {p:'\n'.join(difflib.unified_diff(old.get(p,'').splitlines(),
                    files.get(p,'').splitlines(), 'before/'+p, 'after/'+p, lineterm=''))
                for p in changed}
        run = dict(sha=sha, revision=sha if ref == 'working' else commit, ref=ref,
                   title=title, **analysis, changed=changed, diff=diff, **observation)
        run['impact'] = compare(history[-1] if history else None, run, changed)
        run['affected'] = run['impact']['affected']
        history.append(run)
        old = files
    if not any(h['edges'] for h in history):
        raise ValueError(f'no Python modules under {root}')
    return history


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', nargs='?', type=Path)
    p.add_argument('--source-root', help='import base relative to project, e.g. src or .')
    p.add_argument('--refs', nargs='+', help='Git revisions in chronological order or working')
    p.add_argument('-o', default='Invariant.html')
    p.add_argument('--strict', action='store_true', help='require final checks.json (2 if absent, 1 if checks fail)')
    args = p.parse_args()
    refs = args.refs or (['working'] if args.root else ['demo-base','demo-broken','demo-fixed'])
    root = (args.root or HOME/'sample').resolve()
    history = analyze(root, refs, args.source_root)
    payload = json.dumps(dict(report_version=3, name=root.name if args.root else 'Roastery', runs=history,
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
    html = template.replace('/*DATA*/', "JSON.parse("+json.dumps(payload)+")")
    with NamedTemporaryFile('w', dir=out.parent, encoding='utf8', delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(html)
            stream.close()
            temp.replace(out)
        finally:
            temp.unlink(missing_ok=True)
    parse_failed = False
    for h in history:
        for item in h['imports']:
            if item['category'] == 'parse error':
                parse_failed = True
                print(f"{h['ref']} {item['source']}:{item['line']} · parse error · {item['target']}",
                      file=sys.stderr)
        if h['results']:
            failed = sum(not c['ok'] for c in h['results'])
            print(h['ref'], len(h['edges']), 'modules,', failed, 'failed checks')
        else:
            print(h['ref'], len(h['edges']), 'modules, Structural Analysis —',
                  h['evidence'] + ':', h['reason'],
                  file=sys.stderr if h['evidence'] == 'Invalid' else sys.stdout)
    final = history[-1]
    if parse_failed or any(h['evidence'] == 'Invalid' for h in history):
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
