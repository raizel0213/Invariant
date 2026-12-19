# Historical report contract · version 4

The HTML embeds one JSON payload with report_version, name, initial and ordered runs. The renderer rejects a mismatched report version. This version belongs to the report, independent of checks.json. M4 preserves the v3 impact fields and adds evidence, meta, reason, evaluated, per-result id and status, transitions and missing_required. See [the v1 evidence contract](EVIDENCE.md) and [CI policy](CI.md).

## Inputs and identity

The CLI resolves Git refs to full commits, reads regular Python blobs by object ID with git cat-file --batch and never checks out a revision. Working snapshots read regular files. The same exclusions and M2 resolver apply. revision contains a full commit ID or the literal working label. sha is a short display label. Path identity is project-relative with slash separators, including src/. An explicit root must be valid for each run. Automatic detection is local to each run. A root switch warns that topology may reflect layout rather than code edits.

Comparison is between consecutive supplied runs, regardless of skipped commits or ancestry. The preceding run supplies the earlier edges and import records, including deleted paths. Each run retains edges, imports, warnings, source_root, changed, affected, diff, rows and results. File comparisons use decoded text. A rename or move has no inferred identity. A single empty source scan still fails. A history may include an empty source snapshot provided that at least one run has modules.

## impact fields

| Field | Meaning |
|---|---|
| previous, current | Earlier and selected revision identifiers. Null previous marks the first snapshot. |
| changes | Each path in either snapshot mapped to added, deleted, modified or unchanged. Baseline paths are unchanged. |
| relations | Sorted added, removed and retained pairs in importer → dependency order. Baseline has no edge delta or retained pairs. |
| before, after | Each contains distance by reachable path, parents by path and ordered stages of sorted path IDs. |
| phases | Nonempty traces in before then after order, or both when distances, stages and parents coincide. Empty for no changes. |
| affected | Sorted distinct union of reachable paths. Mirrored in the existing run field. Membership in each distance map gives previous-only, current-only or both. |
| partial, warnings | Conservative limitations from either resolver and import-root changes. Missing edges are unknown when parsing or resolution fails. |

## Correctness rules

Seed each snapshot with the intersection of directly changed paths and its nodes. A deleted file seeds only the earlier graph. An addition seeds only the later graph. Each seed has distance zero, even when another changed module imports it. Form reverse adjacency separately and perform multi-source breadth-first search. First discovery gives minimum import hops to any seed. Keep every predecessor at exactly one smaller distance. A cycle cannot enter a predecessor chain because distance strictly decreases. Each reachable path appears once per trace. Following the lexicographically first predecessor at each hop gives a deterministic shortest explanation. Reverse the resulting list for display. Expand each step using the matching snapshot's importer, dependency and first local import site. The Markdown export retains all supporting sites and all equal-distance predecessors.

Each traversal visits O(V + E) items before sorting, with O(V + E) auxiliary space. Sorting canonicalizes path lists, edges and ties. No enumeration of complete alternative paths is required. A comparison may show the union as context. It never traverses that union. If A imported B only before and B imported C only after, selecting C alone cannot reach A via B. A and B may themselves be changed seeds. That fact establishes no route from C to A.

## Interpretation and interaction

The visible map includes only the selected side or the comparison overlay. Its counts refer to that view. A replay step uses the phase's backend stage and parent list, including ties. Each particle runs along an existing supporting import in reverse. Matching traces can share playback even if source line numbers changed. Evidence is still displayed per snapshot. A focused path highlights only its own steps. A new selection clears playback, focus and obsolete camera state. Motion off retains manual scrubbing and an immediate summary. An invalid source file produces a partial map and CLI exit 2. A missing local relationship can trigger warnings without a fatal parse error.

Reachability is a static estimate. It does not establish execution, row lineage or causality. Baseline, skipped revisions, changing roots, missing evidence and syntax errors constrain conclusions. Source diffs and import statements can expose sensitive information.
