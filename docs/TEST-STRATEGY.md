# Verification strategy and traceability

All cases below are planned. No application test, CI job, benchmark or browser run is claimed by this plan. P0 gates the competition release. P1 and P2 rows follow the corresponding scope decisions in [requirements](REQUIREMENTS.md).

## Test boundaries

Use standard-library unittest for pure analysis, temporary Git histories and CLI subprocess assertions. Extend test_invariant.py and the Node VM assertions in test_ui.cjs. Node 20+ is a development tool only. Validate the actual generated artifact in Chromium as a separate gate. Use hand-authored expected relationships and evidence independent of production algorithms. Include a failing case and a control for every rule.

Never import or run a third-party repository, its tests, hooks, setup, build, dependencies or capture scripts. Exercise the analyzer from its trusted installation outside inspected roots. Only the existing trusted sample/capture.py may be run as a fixture producer under AGENTS.md. Construct other observations as test data. Keep temporary outputs isolated from inspected trees.

## Acceptance matrix

| Test | Requirement | Layer | Inputs and expected result |
|---|---|---|---|
| T01 | F01 | CLI and VM | Scan a two-file non-Git directory without checks.json. Expect both nodes, one edge, blank baseline diff, Missing, no green verdict or percentage, working navigation and export. Empty and inaccessible roots exit 2. |
| T02 | F02 | Unit and integration | Mirror a nested package at root and under src/. Include import aliases, from . import sibling, parent imports and initializers. Compare exact canonical edges to a hand-written list for disk and Git. |
| T03 | F03 | Unit | Include a cycle, repeated edge, standard library, missing external, ambiguous package/file pair, beyond-root relative and dynamic import. Assert finite traversal, one edge per pair and explicit diagnostics without invented edges. |
| T04 | F04 | Git integration | Compare baseline, added file, rewired imports, deleted file, rename and working tree. Check adjacent diffs, edge sets, hashes and exclusions. Invalid refs and syntax errors name the problem and exit 2. Verify inspected HEAD and tracked bytes unchanged. |
| T05 | F05 | Python, VM and browser | Supply a deletion, multiple seeds, ties, cycle and a route changed between revisions. Assert exact before/after distances, labelled predecessor edges and union count. Check that every replay step exists in its source graph, the final union matches export and no hybrid edge sequence appears. |
| T06 | F06 | Unit | Cover all six evidence states. Mutate one byte, path or root to force Stale. Reject malformed JSON, missing producer/time, duplicate IDs, unknown versions/modules, empty captures, wrong containers, nonfinite values and reversed bounds. Unavailable evidence never produces a verified pass. |
| T07 | F07 | Unit | Filter tests include equal counts with wrong members, duplicates, empty results and strict equality at reorder. Sum tests include exact integer money and a one-unit error. Unique tests include three repetitions of one business key. Range tests include both endpoints and one violation on each side. Assert notes and values. |
| T08 | F08 | Integration | Hold rows and definitions fixed for a failure and fix. Then change only rows, threshold, module, check name or ID and remove a failed check. Only comparable verified outcomes recover. Reordered rows preserve identity. |
| T09 | F09 | CLI | Assert report-only and strict codes for every status using the exit table. Exercise earlier failure then final pass, missing earlier evidence, invalid earlier evidence, removed required ID, simultaneous failure and error, invalid output and strict legacy. Inspect report labels as well as process status. |
| T10 | F10 | VM and browser | Exercise rule selection, graph inspection, tabs, orbit, zoom limits, drag, keyboard, 2D, replay, pause, scrub, explosion, reset, revision switching and actual Markdown download. Compare selected revision, disclosed status and affected list in saved text. Repeat with no checks. |
| T11 | F11 | P1 integration | Check a direct path, equal-length alternatives and a disconnected rule. Verify deterministic route choice and competing explanations without a causal claim. |
| T12 | F12 | P2 research | Compare manually labelled function and framework examples to module-level results. Record missed and speculative relationships, costs and a go/no-go decision. |
| T13 | N01 | Negative integration | Use inert sentinel fixtures, symlinks to outside source or captures, untrusted filenames, markup-like subjects and JSON values. Verify no application or helper execution, no out-of-root reads, literal rendering, safe export and disclosure warning. |
| T14 | N02 | Benchmark | Run the hardware protocol below. Compare all repetitions with the stated budgets and retain raw measurements. |
| T15 | N03 | Reproducibility | Shuffle file enumeration and repeat generation. Compare normalized payload, ordered stages and diagnostics. Simulate interrupted output replacement and confirm prior valid HTML survives. |
| T16 | N04 | Release | Complete the independent cases and release checklist below. Retain evidence for each gate or mark it blocked. |
| T17 | C01 | Compatibility | Test Python 3.11 and 3.12. Run working mode without Git in PATH, then history with Git. Use an offline clean Chromium profile without Node or a web server to open the result. |
| T18 | C02 | Regression | Restore original tags, compare the roastery oracle below, check legacy labels and run equivalent v1 fixtures. Verify positional root, --refs, -o and --strict, including legacy strict exit 2. |
| T19 | N05 | P1 browser | On a larger graph, focus one subgraph, inspect its neighbors, restore full view and verify counts and selection. |

## Regression and browser protocol

Before implementation, save 0.4 reference screenshots and control states for the three original tags. Keep the approved palette, framing, cube geometry, labels, orbit, layers and camera controls. Compare stable frames at identical viewport, zoom, browser and font settings, pausing motion for still comparisons. Review visual differences manually. Allow documented status and evidence text corrections. Verify motion separately at normal and reduced-motion settings.

The roastery oracle has seven nodes, eight local edges, 12 rows, inventory value 5678 and Tea counts 3 → 6 → 3. The broken capture adds SKU-07, SKU-08 and SKU-10. Replay follows filters.py → inventory.py → summary.py → capture.py. Legacy results remain unverified. Use separate v1 snapshots for verified outcomes. Do not relabel legacy records retroactively.

At 1366×768 and a narrow 390-pixel viewport open local HTML with networking disabled. Check clipping, focus order, keyboard reset, pointer capture, resize, console errors and network requests. Verify historical-only nodes and labels. Save screenshots, browser version and downloaded Markdown. A VM pass cannot replace this check.

## Independent project validation

Select two unrelated, permission-compatible upstream snapshots, one nested src/ package and one small flat application. Record origin, license, revision, root and size. Before inspecting output, manually label at least ten local edges per project (or every edge if smaller), intentional unresolved examples and one changed path where two revisions are available. Compare the selected edges and reverse dependents, log omissions and extra edges and explain limitations. Require all declared supported cases to match. Show structural usefulness without checks.json. Separately use trusted synthetic captures for a reproducible business regression. Never attribute synthetic observations to an upstream project.

## Proposed resource budgets

Target Arch Linux, Intel Celeron N4020, 4 GB RAM, Intel UHD Graphics 600, modern Chromium at 1366×768. Record browser, Python and Git versions, display scale, background workload and available memory. Results on another host are proxy data only.

Use a deterministic 25-module source-only smoke case and a 100-module, 200-edge, three-revision case with 25 changed paths, 1,000 rows and four rules per revision. Record generator settings and input sizes. Run one cold and five warm trials per case with the same browser profile reset between trials. Record cold values separately. Apply the following proposed gates to each case.

- Warm median CLI generation ≤ 10 seconds, peak analyzer process-tree RSS ≤ 256 MiB and HTML ≤ 10 MiB.
- Warm median local open to usable controls ≤ 5 seconds. Incremental browser process-tree RSS ≤ 512 MiB over a clean blank profile.
- During a 30-second orbit and replay, measure at least 20 selections or scrubs. Require 95th percentile input-to-next-visible-update ≤ 250 ms, no crash and no invalid projected coordinates.

Use a monotonic timer, sampled Linux process memory and Chromium performance traces. Record sampling interval, raw values, median, maximum and any swap activity. Include the first cold run in memory checks. If a budget fails, identify the bottleneck and rerun after changes. Do not move a threshold silently.

## Release checklist

Run python3 -m unittest -v, python3 invariant.py and node test_ui.cjs on the trusted product checkout. Keep the trusted sample capture comparison. Update the workflow alongside the stricter legacy policy so expected code 2 is explicitly asserted and the separate verified v1 controls gate on 0 and 1. A failed command must not be masked. Require a successful authorized GitHub Actions run tied to the candidate commit.

Restore the release in a clean directory with its bundle, tags, offline HTML, fonts/license, documentation and examples. Rehearse the independent scan and verified regression. Archive command outputs, fixture identities, browser evidence, measurements, known limitations and commit IDs in the [ledger](CODEX-EVIDENCE.md). If real hardware or remote CI is unavailable, keep the corresponding release gate open.
