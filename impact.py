"""Snapshot-local impact. No traversal may see edges from two revisions."""
from collections import deque


def trace(edges, changes):
    """BFS from every present change. All equal-distance predecessors form a DAG."""
    users = {p: [] for p in edges}
    for source, targets in edges.items():
        for target in targets:
            users[target].append(source)
    seeds = sorted(set(changes).intersection(edges))
    queue = deque(seeds)
    distance = dict.fromkeys(seeds, 0)
    parents = {s: [] for s in seeds}
    stages = [seeds] if seeds else []
    while queue:
        node = queue.popleft()
        hop = distance[node] + 1
        for user in users[node]:
            if user not in distance:
                queue.append(user)
                distance[user] = hop
                parents[user] = []
                if len(stages) == hop:
                    stages.append([])
                stages[hop].append(user)
            if distance[user] == hop:
                parents[user].append(node)
    return dict(distance=distance, parents={p:sorted(parents[p]) for p in sorted(parents)},
                stages=[sorted(stage) for stage in stages])


def pairs(edges):
    return {(p,t) for p,targets in edges.items() for t in targets}


def compare(previous, current, changed):
    baseline = previous is None
    old = {} if baseline else previous['edges']
    new = current['edges']
    changes = dict.fromkeys(sorted(old.keys() | new.keys()), 'unchanged')
    for p in changed:
        changes[p] = 'deleted' if p not in new else 'added' if p not in old else 'modified'
    a = pairs(old)
    b = set() if baseline else pairs(new)
    relations = {k: [list(edge) for edge in sorted(v)] for k,v in
                 [('added', b-a), ('removed', a-b), ('retained', a & b)]}
    before, after = trace(old, changed), trace(new, changed)
    phases = [name for name, t in [('before', before), ('after', after)] if t['stages']]
    if phases and before == after:
        phases = ['both']
    affected = sorted(before['distance'].keys() | after['distance'].keys())
    warnings = []
    for side, run in [('Previous', previous), ('Current', current)]:
        if run and run['warnings']:
            warnings.extend(f'{side} · {w}' for w in run['warnings'])
    if previous and previous['source_root'] != current['source_root']:
        warnings.append('Import root changed. Edge differences may reflect layout changes.')
    return dict(previous=None if baseline else previous['revision'], current=current['revision'],
                changes=changes, relations=relations, before=before, after=after, phases=phases,
                affected=affected, partial=bool(warnings), warnings=warnings)
