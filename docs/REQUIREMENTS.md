# Release requirements and acceptance

These are planned requirements. P0 is essential. P1 is optional within the month. P2 is deferred. Each row has a planned test in [TEST-STRATEGY.md](TEST-STRATEGY.md). [DECISIONS.md](DECISIONS.md) records proposed policies that extend the approved product direction.

## Functional requirements

| ID | Priority | Required behavior and observable acceptance |
|---|---|---|
| F01 | P0 | Given a local Python root without Git or checks.json, generate a working-tree map, imports, reverse users and diagnostics. Show Missing, no pass percentage and no invented baseline diff. Empty roots with no analyzable modules fail clearly. |
| F02 | P0 | Index one selected import root, detecting a conventional src/ layout or allowing an explicit root. Resolve absolute and relative imports, nested packages, package initializers and aliases without loading code. Canonical paths are root-relative, slash-separated and stable across revisions. |
| F03 | P0 | Deduplicate edges, terminate cycles and diagnose unresolved, ambiguous, external-candidate and unsupported dynamic imports with file and location where available. Separate standard-library roots. Do not guess between colliding modules or claim installed package availability. |
| F04 | P0 | Read ordered Git commits and optional final working tree without checkout. Use the same exclusions and source root throughout. Compare adjacent supplied snapshots for added, modified and deleted Python paths, unified diffs and added or removed edges. Treat renames as delete plus add. Record resolved IDs and labels. |
| F05 | P0 | Compute potential impact once in Python according to the contract below. The static affected count, module inspector, replay, timeline and export must agree on the distinct paths, including deleted nodes and removed edges. |
| F06 | P0 | Validate versioned capture metadata, row and check identities, module paths, field types, numeric finiteness and bounds before evaluation. Reject unknown versions and malformed records with a precise reason. Apply the evidence table below independently per snapshot. |
| F07 | P0 | Evaluate filter by ID multiplicity, sum by row products, unique by repeated distinct values and range by inclusive limits. Preserve failing and passing controls. Show exact unexpected and missing IDs or violating rows and expected versus observed totals. |
| F08 | P0 | Match checks by stable ID. Report added, removed, changed definitions, changed inputs and changed outcomes separately from source diffs. Only label a comparable verified failure followed by a verified pass as recovered. A disappeared check never recovers. |
| F09 | P0 | Implement the exit table below. Print revision, evidence status and diagnostics. Keep usable structural results for missing, stale, legacy or invalid evidence. Never emit a successful business verdict for unavailable evidence. |
| F10 | P0 | Preserve the approved offline map and controls. Render structural-only, historical and evidence views without assuming a selected rule. Export the selected revision, evidence status, warning summary, changes and potential impact to Markdown. Distinguish declared rule associations from inferred paths. |
| F11 | P1 | For a selected rule show one deterministic shortest supporting route per relevant graph, or an explicit absence of a known route. Label changed inputs and expectations as competing explanations. |
| F12 | P2 | Evaluate function-level diffs and framework-specific relationships on labelled examples. Require a separate scope decision and measured error cases before product integration. |

## Shared snapshot and replay contract

Retain name, initial and ordered runs. Add a report schema version separate from capture version. Every run carries ref, full revision identity or working label, title, current edges, diagnostics, changed paths with change kind, source diffs, evidence status, rows and results (possibly empty), rule transitions and impact. Reject unsupported report versions visibly. Display short hashes only as labels.

For each adjacent pair, seed all changed paths present in each graph separately. Traverse reverse imports breadth-first in each graph. The first snapshot has no changes. Store the sorted union of reachable paths with before and after distances (absent where unreachable), node presence, and predecessor edges labelled by snapshot. Count each path once, including changed roots. Normal arrows mean importer → imported. Replay reverses only supported predecessor edges, with phase and hop from the corresponding traversal. Show previous and current routes separately when they differ, collapsing identical routes. Never traverse a hybrid path formed only by combining revisions. Retain deleted paths as labelled historical nodes. The browser renders the supplied stages, including ties, without recalculating reachability. Disable replay on an empty impact set.

## Evidence contract and edge cases

Proposed v1 extends the 0.4 rows and checks with schema_version, capture_id, captured_at (UTC), producer, source_root, fingerprint algorithm and digest, plus a stable check ID per rule. Require nonempty rows and checks for v1. Every row has a unique nonempty stable string ID. A uniqueness check can target a separate business key. A valid filter may observe an empty selection. Distinguish absent actual from an empty list. Validate actual for filter and sum. Range and unique derive observations from rows. Reject duplicate check IDs, unknown modules, non-list fields, empty products, missing referenced keys and inverted limits. Legacy captures retain their original validation rules.

Compute SHA-256 over sorted selected Python paths and exact source bytes with length-prefixed UTF-8 paths and length-prefixed contents (unsigned 64-bit big-endian lengths). Exclude the capture and report. Use the same relative paths and exclusions for producers, Git and disk. A complete source match establishes consistency only. It cannot authenticate a producer or establish that external inputs are current.

| Status | Decision in precedence order | Presentation |
|---|---|---|
| Missing | No capture at the selected root | Structural results only |
| Invalid | Unreadable, malformed, unsupported or inconsistent capture | Explain error and suppress verdict |
| Legacy unverified | Valid unversioned 0.4 capture | Allow recorded comparisons, clearly labelled unverified |
| Stale | Valid v1 with mismatched source identity or digest | Explain mismatch and withhold verification |
| Passing | Valid matched v1 and every check passes | Verified recorded pass |
| Failing | Valid matched v1 with one or more failures | Verified recorded failure |

For recovery require the same ID, module, normalized rule definition excluding display name and actual, and equal input rows keyed by stable ID in adjacent snapshots. Otherwise show the outcome with the differences, without claiming recovery. Skipped commits limit attribution.

## CLI policy

| Exit | Report-only mode | Strict mode |
|---|---|---|
| 0 | Report generated, including a reported failure or missing, stale or legacy evidence | Final snapshot Passing with no unresolved evidence requirement |
| 1 | Unused | Final snapshot Failing, provided no higher-priority error applies |
| 2 | Invalid capture anywhere, bad arguments, inaccessible root, invalid ref, parsing failure or write failure | Same errors, plus final Missing, Stale or Legacy unverified, or disappearance of a previously required check |

Exit 2 takes precedence over 1. Treat IDs present in earlier matched v1 snapshots as required through the final strict snapshot. Earlier missing, stale and legacy snapshots remain labelled gaps and cannot prove transitions. Earlier verified failures allow a successful final gate. Ordinary unresolved imports warn and limit reachability. Fatal source errors identify the offending ref and path and stop with 2. Never silently substitute the demo for a failed user selection.

## Non-functional and compatibility requirements

| ID | Priority | Required behavior and observable acceptance |
|---|---|---|
| N01 | P0 | Never execute inspected code or repository-configured helpers. Read local source and Git objects only. Reject out-of-root traversal, skip symlinks consistently, escape untrusted filenames, metadata and evidence in HTML and Markdown, and warn about embedded data. |
| N02 | P0 | Meet the proposed N4020 budgets in the test strategy on the named machine. Record time, memory, interaction latency and report size. Label proxy measurements separately. |
| N03 | P0 | Identical ordered inputs yield identical graph, stages and verdicts regardless of file enumeration order. Keep diagnostics actionable. Preserve existing output on failed generation. |
| N04 | P0 | Provide a reproducible release with passing backend, UI and GitHub Actions records, real-browser results, independent cases, benchmarks, limitations, instructions, evidence ledger and reviewable local history. Record gaps openly. |
| C01 | P0 | Support Python 3.11+ using the standard library, local Git for history only and modern Chromium on Arch Linux. No runtime Node, server, API key, network or package download. Verify 3.11 and 3.12 as the minimum test matrix. |
| C02 | P0 | Preserve original tags, 0.4 legacy readability, existing CLI root, --refs, -o and --strict forms, and the original visual design. Document the stricter legacy exit policy. Provide separate matched v1 scenarios without rewriting history. |
| N05 | P1 | Offer a focused view for larger graphs when benchmark evidence justifies it. Preserve full counts and return to the original map without losing selection. |
