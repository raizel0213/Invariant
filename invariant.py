"""Build an offline report without importing project code."""
import base64
import argparse
from evidence import classify, compare_rules, evaluate, number, VERIFIED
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


def working_blobs(root):
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob('*.py') if not p.is_symlink() and p.is_file()
            and included(p.relative_to(root).as_posix())}


def analyze(root, refs, source_root=None, *, allow_empty=False):
    def git_bytes(*args):
        return subprocess.check_output(['git', '-C', root, *args])

    def git(*args):
        return git_bytes(*args).decode()
    if not root.is_dir():
        raise ValueError(f'choose a Python source directory: {root}')
    history = []
    required = set()
    old = {}
    for ref in refs:
        if ref == 'working':
            blobs = working_blobs(root)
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
        observation = classify(read_capture, blobs, analysis['source_root'])
        changed = sorted(p for p in files.keys() | old.keys()
                         if history and old.get(p) != files.get(p))
        diff = {p:'\n'.join(difflib.unified_diff(old.get(p,'').splitlines(),
                    files.get(p,'').splitlines(), 'before/'+p, 'after/'+p, lineterm=''))
                for p in changed}
        run = dict(sha=sha, revision=sha if ref == 'working' else commit, ref=ref,
                   title=title, **analysis, changed=changed, diff=diff, **observation)
        run['impact'] = compare(history[-1] if history else None, run, changed)
        run['affected'] = run['impact']['affected']
        run['transitions'] = compare_rules(history[-1] if history else None, run)
        ids = {r['id'] for r in run['results']} if run['evidence'] in VERIFIED else set()
        run['missing_required'] = sorted(required - ids) if ids else []
        required.update(ids)
        history.append(run)
        old = files
    if not allow_empty and not any(h['edges'] for h in history):
        raise ValueError(f'no Python modules under {root}')
    return history


def write_report(history, root, out, *, name, initial):
    """Render a single analyzed history for either CLI without rereading Git."""
    payload = json.dumps(dict(report_version=4, name=name, runs=history, initial=initial),
                         allow_nan=False).replace('<', r'\u003c')
    if out.resolve().is_relative_to(root):
        raise ValueError('choose an HTML output outside the inspected project')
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


def analysis_failed(history):
    return any(h['evidence'] == 'Invalid' or
               any(item['category'] == 'parse error' for item in h['imports'])
               for h in history)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', nargs='?', type=Path)
    p.add_argument('--source-root', help='import base relative to project, e.g. src or .')
    p.add_argument('--refs', nargs='+', help='Git revisions in chronological order or working')
    p.add_argument('-o', default='Invariant.html')
    p.add_argument('--strict', action='store_true', help='require matched final evidence and all earlier verified IDs (1 failure, 2 insufficient)')
    args = p.parse_args()
    refs = args.refs or (['working'] if args.root else ['demo-base','demo-broken','demo-fixed'])
    root = (args.root or HOME/'sample').resolve()
    history = analyze(root, refs, args.source_root)
    write_report(history, root, Path(args.o), name=root.name if args.root else 'Roastery',
                 initial=1 if not args.root and not args.refs else len(history)-1)
    for h in history:
        for item in h['imports']:
            if item['category'] == 'parse error':
                print(f"{h['ref']} {item['source']}:{item['line']} · parse error · {item['target']}",
                      file=sys.stderr)
        print(h['ref'], len(h['edges']), 'modules,',
              (str(sum(not c['ok'] for c in h['results'])) + ' recorded mismatches ·'
               if h['results'] else 'Structural Analysis —'),
              h['evidence'] + ':', h['reason'],
              file=sys.stderr if h['evidence'] == 'Invalid' else sys.stdout)
    final = history[-1]
    if analysis_failed(history):
        return 2
    if args.strict:
        if final['evidence'] not in VERIFIED:
            print(final['ref'], final['evidence'], '— strict mode needs matched v1 evidence', file=sys.stderr)
            return 2
        if final['missing_required']:
            print('Missing required checks:', ', '.join(final['missing_required']), file=sys.stderr)
            return 2
        return int(final['evidence'] == 'Verified failure')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, TypeError, KeyError, OSError, SyntaxError, subprocess.CalledProcessError, ArithmeticError) as error:
        print('Cannot build report:', error, file=sys.stderr)
        sys.exit(2)
