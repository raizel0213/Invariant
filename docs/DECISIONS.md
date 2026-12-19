# Engineering decisions

Phase 2 records the approved direction and proposed implementation details. No entry claims a feature has shipped. The [requirements](REQUIREMENTS.md) control acceptance. Earlier documentation remains a record of 0.4.

## D01 · Structural analysis first

**Approved.** Source inspection works without Git or business evidence. Add history when refs are available and business outcomes when compatible observations exist. Requiring a capture for every scan would simplify the renderer but prevent first use on ordinary projects. Separate states require a zero-check path throughout the dashboard and export.

## D02 · Static package resolution

**Approved boundary, proposed resolver.** Use a source index and Python AST within a selected root. Resolve package-relative names and aliases without importing modules. Prefer an explicit root where automatic src/ detection is ambiguous. A live interpreter could resolve some dynamic behavior but could execute arbitrary initialization. Report uncertainty and defer framework and function inference. This sacrifices runtime completeness to preserve safe, repeatable inspection.

## D03 · Separate observations from their provenance

**Approved integrity goal, proposed v1 format.** Use stable row and check IDs, producer metadata and a digest of the selected source manifest. A timestamp alone cannot identify source bytes. Storing the enclosing commit ID inside its own capture creates a circular dependency. A digest excludes generated artifacts and works on disk and in Git. Exact bytes make line-ending differences observable. A match cannot prove that a producer was truthful or that data outside the source root is fresh.

Retain historical captures as Legacy unverified. Rewriting tagged history or adding fingerprints after the fact would erase the distinction between observed provenance and reconstruction. Build separate matched examples. Require an independently stable row ID when testing repeated business keys.

## D04 · Separate report generation from CI verification

**Proposed policy.** A successful report can describe a failure or unavailable evidence. Strict mode requires a verified final outcome. Reserve 1 for a verified business failure and 2 for invalid input, incomplete strict evidence or operational errors. The full precedence table is in [requirements](REQUIREMENTS.md). A single nonzero status would hide the difference between a bad observation and a bad invocation.

Preserve final-snapshot gating so earlier failures can demonstrate recovery. Block silent removal of previously required checks. Changed rules or inputs remain visible and cannot prove recovery. The current 0.4 workflow expects strict success on legacy captures. Change that assertion and introduce matched controls together in M4.

## D05 · One authoritative impact model

**Approved consistency goal, proposed traversal.** Compute reverse reachability separately on old and new graphs in Python and retain predecessor edges and distances. Comparing only the current graph loses deleted paths. Traversing a merged graph can invent a route that never existed. Separate traversals use more payload space but make each replay step reviewable. Count unique paths once. JavaScript handles timing and projection.

## D06 · Preserve the approved visual experience

**Approved.** Keep the 0.4 offline SVG renderer, tuned sample positions, fonts, controls, motion and decorative layers. A replacement rendering framework would add work and increase visual regression risk on the target laptop. Change evidence text and state handling only where needed for accuracy. Use existing visual surfaces to distinguish prior-only relationships and avoid implying that animation represents observed execution. Capture baseline frames before changing presentation logic.

## D07 · Keep the release small and measurable

**Approved target, proposed budgets.** Retain standard-library Python and a self-contained local HTML report. Keep Node and browser instrumentation in development. A hosted service or mandatory cloud processing would undermine portability. The trade-off is that all embedded data travels with the report and large graphs cost memory. Warn users before sharing and measure both analyzer and browser on the N4020. Defer graph expansion and optimizations until tests identify a need.

## D08 · Preserve verifiable development evidence

**Approved.** Keep original commits, tags and evidence logs. Record actual prompts or labelled excerpts, outcomes, failed checks, decisions and commit references in [CODEX-EVIDENCE.md](CODEX-EVIDENCE.md). A retrospective narrative alone cannot establish model selection or test success. Unknown values remain unknown. Use one reviewable purpose per future commit and keep unverified release gates visible.
