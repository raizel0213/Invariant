# Why Invariant
A stock filter once expanded ten matches to hundreds of rows. Rechecking the numbers, reproducing the failure and separating it from changing inventory took far longer than spotting the symptom.

A maintainer reviewing a Python change needs to see which rule failed, what evidence supports it, which modules import the changed file and whether the next capture resolves it. Use small JSON snapshots tied to Git revisions. Analyze them offline without importing application code. Track the precise row IDs so equal counts cannot hide a wrong result. Scope the first release to a Python source root with absolute local imports. A changed file is a clue, not proof of causation.

Acceptance test
- Compare a working stock filter with one that drops a category. Show the extra IDs and upstream modules.
- Show a passing fix against the same fixture.
- Run without accounts, a server, third-party packages or an API key.

## M2 · Package-aware static imports

The original acceptance case above remains the visual baseline. This extends the absolute-only scope. F02 and F03 use one import index per snapshot. No find_spec, sys.path mutation, interpreter import of project files or dependency installation is required.

### Identity and precedence

1. Keep paths relative to the supplied project directory, including any src/ prefix. Use the same Python file exclusions on disk and in Git. Ignore symlink entries. Decode Python bytes using tokenize.detect_encoding. Keep malformed files as nodes, emit a partial-map diagnostic and exit 2 after writing the report.
2. An explicit --source-root selects a relative directory in the snapshot. Reject absolute paths, parent traversal and empty selections. Otherwise choose src/ when it contains Python files without src/__init__.py, or use the project directory. No workspace paths are appended to the interpreter search path.
3. Index valid identifier components through uninterrupted __init__.py boundaries. Map a package name to its initializer. Other files can still import indexed names. Overlapping automatic root names and module/package collisions block affected lookups, including descendants. Explicit selection resolves root ambiguity only.
4. Anchor a relative import at the containing package, ascending level minus one. Never fall back to a global basename when this fails. For absolute references, check ambiguity, exact local match, missing child of a local root, unsupported namespace, standard-library root and finally possible external root.
5. For import a.b, record a.b. For from a import b, retain the explicit a dependency and add a.b if a is a package with an indexed child. For from . import b, resolve the child directly. For from a.b import f, an ordinary module b is the target. Do not infer that f is a file. Package attributes may shadow children at runtime. Missing relative children may instead be attributes. These diagnostics describe the static model only.

### Snapshot extension and costs

The original graph(files) triple and importer-to-sorted-target edges remain available. Each run adds source_root and imports. Each record contains source, target, line, statement and category. A resolved target is a project path. Other targets are names or error details. Dynamic calls omit arguments and parsing failures omit source text. Encoding errors use line 1 as a file-level marker. Duplicate sites remain inspectable even though adjacency lists deduplicate and omit self-edges. Records follow path and source position. No recursive loading is needed for cycles.

Use the selected module popup or Imports for detail. Keep geometry separate from provenance. Compact package labels use distinct path suffixes and /init for initializers. Where necessary, numbered labels distinguish long names. A crowded projection may hide a label if no free row remains. Full paths remain available through node titles and inspection.

The index avoids scanning all files per import. Statement extraction uses AST byte offsets over one UTF-8 line split per file. Remaining costs include sorting AST sites, per-blob Git subprocesses, per-site payload growth, repeated SVG construction and pairwise label placement. The working-tree timings in the ledger do not characterize these last two browser costs. Cross-revision replay semantics remain unchanged.

## M3 · Historical impact

The M2 description above records the earlier implementation. M3 replaces per-file Git launches with batch reads by blob ID. The analyzer passes each pair of resolved snapshots to impact.compare. Python owns the two traversals and their predecessor sets. The browser uses a shared spatial layout for continuity but never derives reachability from it. See [the report contract](HISTORY.md).

The existing projected SVG, fonts, dark surfaces, cube geometry, rule panel and offline structure remain. Revision cards add counts, the map gains snapshot filters and an inspected module uses the sidebar so it does not cover the graph. Dismiss restores the original panel. Dashed boundaries, labels and line styles supplement color. A small centering adjustment leaves yaw and tilt intact. The actual recorded rule status remains independent of the change badges.

For larger graphs the renderer caches layout and short labels, substitutes simple symbols during navigation, skips decorative particles and redraws at hop boundaries during replay. Explicit explode still exposes the geometry. Every node stays inspectable, including via keyboard. Label fitting can hide overlapping text, so Imports retains full current paths. The report does not promise legible simultaneous labels at hundreds of nodes.

## M4 · Source-matched observations

The [evidence contract](EVIDENCE.md) and [CI policy](CI.md) supersede the legacy strict policy. The analyzer passes the already-read bytes and resolved import root to evidence.classify. Working snapshots and historical Git blobs share the same digest implementation. No browser action hashes source. A timestamp alone cannot establish which bytes were inspected. Embedding an enclosing commit ID in its own capture would be circular. Per-file hashes make a mismatch explainable at the cost of a larger capture. The report keeps digest pairs and differences instead of duplicating full manifests.

Validation precedes evaluation. A malformed capture is rejected as a unit to avoid quietly dropping a failing check. In a valid mixed capture individual verdicts remain visible and any failure controls the aggregate. The recorded arithmetic of stale and legacy observations remains inspectable with zero verified evaluations. evidence.compare_rules compares adjacent matched data only. The gate tracks required IDs across the whole selection independently of adjacent comparison. The trusted helper requires an explicit fresh export, while the synthetic scenario runner is separate from both inspection and packaging.

Report version 4 keeps the M3 graph and the approved layout. A text and symbol badge shows snapshot status. Native details disclose capture metadata, source differences and prior observations by keyboard or pointer. Disclosure does not rebuild the SVG. Cached failure module membership avoids scanning rules during each projected frame. The rule list scrolls separately. The existing motion setting disables short evidence transitions. No animated verification sequence runs in the browser. Rule selection uses the existing camera and the declared association. Static replay remains independent of rule outcomes. Markdown and the inspector share evidence descriptions and prior values.

Remaining rendering work includes SVG regeneration, long rule lists and label placement. Export looks up previous observations per rule, which may be costly for large adjacent captures. Benchmark multi-revision exports separately before making scaling claims.
