"""Compare two Git commits. Write Markdown to stdout and an offline report to disk."""
import argparse
from collections import Counter
from pathlib import Path
import subprocess
import sys

# -I -S excludes the caller's checkout, Python environment and site customizations.
# Only the directory containing this trusted script supplies Invariant modules.
if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from evidence import VERIFIED
from invariant import analysis_failed, analyze, write_report


def literal(value):
    """Single-line GitHub code span with a fixed upper bound and no bidi controls."""
    text = ''.join(c if c.isprintable() and c not in '`<>' else f'\\u{ord(c):04x}'
                   for c in value[:100])
    if len(value) > 100 or len(text) > 120:
        text = text[:120] + '…'
    return f'`{text}`'


def limited(items, count=6):
    labels = [literal(item) for item in items[:count]]
    if len(items) > count:
        labels.append(f'… {len(items)-count} more')
    return ', '.join(labels)


def path_text(trace, name):
    """Follow one deterministic shortest route in this snapshot's predecessor DAG."""
    route = [name]
    while trace['parents'][route[-1]]:
        route.append(trace['parents'][route[-1]][0])
    route.reverse()
    if len(route) > 6:
        labels = [literal(n) for n in route[:2]]
        labels.append(f'… {len(route)-4} intermediate modules …')
        labels.extend(literal(n) for n in route[-2:])
    else:
        labels = [literal(n) for n in route]
    return ' → '.join(labels)


def summary(history):
    base, head = history
    impact = head['impact']
    lines = ['## Invariant · Python impact',
             f"Base `{base['revision']}` → Head `{head['revision']}`", '']
    if not base['edges'] and not head['edges']:
        lines.append('No Python modules found in either snapshot.')
    elif not head['changed']:
        lines.append('No Python changes detected.')
    else:
        for kind in ('modified', 'added', 'deleted'):
            paths = [p for p, change in impact['changes'].items() if change == kind]
            lines.append(f'- **{kind.title()} ({len(paths)})** · {limited(paths) or "—"}')

        if 'added' in impact['changes'].values() and 'deleted' in impact['changes'].values():
            lines.append('\nMoves appear as separate deletions and additions.')

    if impact['partial']:
        warnings = sorted(impact['warnings'], key=lambda w: 'parse error' not in w)
        lines += ['', f"> **Partial analysis** · {len(warnings)} warning{'s' if len(warnings) != 1 else ''}. Some paths may be missing.",
                  *[f'> - {literal(w)}' for w in warnings[:3]]]

    lines += ['', '### Potential dependents',
              'Arrows follow reverse imports from a change. Reachability does not prove a failure.', '']
    if len(impact['affected']) == len(head['changed']):
        lines.append('No additional dependents found in the resolved graphs.')
    else:
        for phase in impact['phases']:
            label = {'before': 'Base', 'after': 'Head', 'both': 'Base and head'}[phase]
            trace = impact['before' if phase == 'before' else 'after']
            stages = trace['stages']
            direct = stages[1] if len(stages) > 1 else []
            indirect = [p for stage in stages[2:] for p in stage]
            lines.append(f'**{label}**')
            for group, paths in [('Direct', direct), ('Indirect', indirect)]:
                lines.append(f'- {group} ({len(paths)})')
                lines.extend(f'  - {path_text(trace, p)}' for p in paths[:4])
                if len(paths) > 4:
                    lines.append(f'  - … {len(paths)-4} more in the HTML report')
            lines.append('')

    if base['external'] or head['external']:
        lines.append(f"External candidates outside the local graph · base {len(base['external'])}, "
                     f"head {len(head['external'])}. Check **Imports** for unresolved dependencies.")
    if lines[-1]:
        lines.append('')
    lines += ['### Business evidence', '']
    for label, run in zip(('Base', 'Head'), history):
        state = run['evidence']
        if state in VERIFIED:
            failed = sum(not result['ok'] for result in run['results'])
            detail = f"{failed} failed out of {run['evaluated']} evaluated"
        else:
            detail = '⚠ No verified verdict. Review the evidence inspector for details.'
        lines.append(f'- {label} · **{state}** · {detail}')
    if all(h['evidence'] in VERIFIED for h in history):
        transitions = Counter(t['kind'] for t in head['transitions'])
        lines.append('- Rule comparison · ' + ', '.join(f'{k} ({v})' for k, v in transitions.items()))
    if head['missing_required']:
        lines.append('- ⚠ Missing previously verified rules · ' + limited(head['missing_required']))
    lines += ['', 'Source matching cannot authenticate the producer or the observations.',
              'Download the HTML artifact and open it locally. Select a module for import sites '
              'and paths, or open **Changes**, **Imports** and **Evidence inspector**.']
    return '\n'.join(lines)


def commit(root, ref):
    # Resolve branch names once. Never let the working-tree sentinel reach analyze().
    return subprocess.check_output(
        ['git', '-C', root, 'rev-parse', '--verify', '--end-of-options', ref+'^{commit}'],
        stderr=subprocess.DEVNULL, text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('base')
    parser.add_argument('head')
    parser.add_argument('-o', '--output', required=True, type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    refs = []
    for label, ref in [('base', args.base), ('head', args.head)]:
        try:
            refs.append(commit(root, ref))
        except (OSError, subprocess.CalledProcessError):
            print(f'## Invariant · {label} revision unavailable\n\n'
                  'Fetch both commits and retry. No impact assessment was made.')
            return 2
    try:
        history = analyze(root, refs, allow_empty=True)
        for label, run in zip(('Base', 'Head'), history):
            run['ref'] = label
        report = summary(history)
        write_report(history, root, args.output, name='Pull request', initial=1)
    except (ValueError, TypeError, KeyError, OSError, SyntaxError, RecursionError,
            subprocess.CalledProcessError, ArithmeticError) as error:
        print(f'## Invariant · Report unavailable\n\n{literal(str(error))}')
        return 2
    print(report)
    return 2 if analysis_failed(history) else 0


if __name__ == '__main__':
    sys.exit(main())
