# Codex development evidence ledger

This ledger supplements [the original build log](evidence.md). It records observed work separately from plans. Git references establish project state, not model authorship. Prompt excerpts below are verbatim selections from user messages, with line wrapping normalized. The original model selector and reasoning settings are not inferred from task difficulty or commit messages.

## E01 · Phase 1 · Read-only engineering assessment

- **Prompt excerpts** — “Perform a comprehensive, read-only engineering assessment of the existing project.” “Do not modify or create files.” “Do not execute inspected third-party repositories.” “STOP after the assessment.”
- **Inputs** — Invariant-Motion.zip, AGENTS.md, README.md, the source and test definitions, release HTML and Invariant.bundle. The first attempt could not access the archive. The second upload was available.
- **Model and reasoning effort** — Exact model variant unknown. Reasoning effort unknown.
- **Work** — Reviewed the backend, sample, frontend, workflow and documentation. Decoded bundled history in memory, checked the pack checksum and compared the release with the Git tree. Inspected embedded observations, import edges and rule outputs without running the inspected code.
- **Verified results** — 11 commits and 21 matching tracked files at 55e44197. Scenario commits demo-base 5d39ca5a, demo-broken a6bd292c and demo-fixed 223807bf. Baseline and fixed trees match. Seven modules, eight local edges, 12 rows, Tea counts 3 → 6 → 3 and total 5678 agree with the fixture. This establishes internal consistency, not independent observation provenance.
- **Findings and decision** — Mandatory checks.json prevents source-only use. Historical affected counts can diverge from current-only replay. The approved interface should be preserved. The owner accepted the assessment in Phase 2.
- **Output** — Assessment delivered in the conversation, including a provisional 61/100 rubric estimate, roadmap and five product questions. The estimate is not an official score.
- **Commit reference** — Reviewed 55e44197073aec0cf718f4024b342842547c119c. No Phase 1 commit.
- **Limits** — No application, test suite, browser, remote CI or benchmark execution by this assessment. Prior local test claims belong to the original build log.

## E02 · Phase 2 · Requirements and engineering planning

- **Prompt excerpts** — “Invariant will be a general-purpose offline Python change-impact analyzer with an optional business regression investigation system.” “Do not implement application features yet.” “Create one meaningful local documentation commit.”
- **Inputs** — Owner's approved Phase 1 assessment, Phase 2 pasted instructions, original archive and restored checkout. Exact model variant unknown. Reasoning effort unknown.
- **Recovery** — Read AGENTS.md. The workspace root had no active Git repository. Restored the original bundle into a new Invariant checkout without overwriting the release. Local origin points to the supplied bundle.
- **Verified repository state** — git bundle verify reported complete history. git fsck --full returned success. git rev-list --count HEAD returned 11 before documentation work. All three tags matched E01. Byte comparison confirmed that all 21 tracked files matched the ZIP. The starting working tree was clean.
- **Owner decisions** — Structural inspection must work independently. Preserve the 0.4 visual experience and static-only inspection. Distinguish six evidence states, unify impact and replay, and qualify the release on low-resource hardware.
- **Planning recommendations** — Use source fingerprints, snapshot-specific reverse traversals, a separate v1 scenario set, explicit strict exit precedence and a 17-day essential plan with three days reserved. Thresholds and exact policies are proposed, not measured.
- **Outputs** — [PRD](PRD.md), [requirements](REQUIREMENTS.md), [roadmap](ROADMAP.md), [test strategy](TEST-STRATEGY.md), [decisions](DECISIONS.md) and this ledger.
- **Planning verification** — Compared requirement IDs, test rows and milestone priorities. All 19 unique requirements have a distinct planned case and matching priority. Local Markdown links resolved. Cross-document review identified the conflict between legacy strict success and the proposed evidence policy. M4 pairs the CI change with matched controls. These checks verify planning coverage only.
- **Commit reference** — Parent 55e44197. The local documentation commit introducing this ledger is identified by git log -1 --diff-filter=A --format=%H -- docs/CODEX-EVIDENCE.md. This avoids embedding a self-referential commit hash.
- **Limits** — Planning only. No product implementation, dependency installation, application tests, browser verification, performance measurement, remote workflow or publication in Phase 2.

## Future entries

Record phase, actual date if known, prompt or labelled excerpt, input revision, exposed model and effort, decision and alternative, changed files, commands and exit codes, failed attempts and corrections, artifact locations, final commit and remaining uncertainty. Link authorized CI records and hardware details when available. Keep sensitive inputs out of shared evidence. Never convert a planned test into a completed result without its execution record.

## E03 · Phase 3 · M1 only

**Request summary** — Enable independent Python source reports without checks.json, test first, retain 0.4 visuals and legacy CI behavior, verify offline use and stop before M2. Model variant and reasoning effort unknown.

**Starting point** — Clean main at d4273606e31d84e26a5bb1d22cb0560d0ee9a23c. Original tags as in E01. Commands below ran from /workspace/Invariant with Python 3.12.14 and Node 24.22.3.

### Baseline and red tests

- python3 -m unittest -v returned 0 with 10 tests. python3 invariant.py and node test_ui.cjs each returned 0.
- Created a temporary non-Git dispatch directory with cli.py importing scheduler and storage, scheduler.py importing storage and notifications, notifications.py importing storage and mailclient, and storage.py importing sqlite3. No capture. Hashed the four files before analysis.
- python3 invariant.py ../work/m1/dispatch -o ../work/m1/review.html returned 2. Exact diagnostic follows.

```text
Cannot build report: [Errno 2] No such file or directory: '/workspace/work/m1/dispatch/checks.json'
```

Regression tests committed first in e6ece69. python3 -m unittest -v and node test_ui.cjs both returned 1. Selected original output follows. The three malformed-input subtests count separately.

```text
FileNotFoundError: [Errno 2] No such file or directory: '/tmp/tmp7e9_ov6s/project/checks.json'
ValueError: unknown check module filters.py
AssertionError: 'Invalid' not found in "Cannot build report: 'rows'\n"
FAILED (failures=6, errors=3)

 const f=focusFile||c.module
                      ^
TypeError: Cannot read properties of undefined (reading 'module')
    at pane (evalmachine.<anonymous>:321:23)
```

The missing capture masked empty-source errors, Git attempted to read a nonexistent blob and a linked capture was followed. The dashboard assumed an active rule. Full red logs were saved locally under ../work/m1/red-python and red-node. These temporary artifacts are outside Git.

### Implementation and verification

Implementation fcd433c isolates optional capture errors after source analysis. Missing and Invalid carry empty results and an explanation. Recorded retains the existing evaluation policy. Strict mode requires final evidence. Invalid input anywhere returns 2 after report generation. Structural views use neutral status, disable Data and export relationships. One new Node assertion initially assumed contiguous text for a statistic. It was corrected to match the label and numeric element separately.

| Command or check | Observed result |
|---|---|
| python3 -m unittest -v | 0, 17 tests passed, including single-file scan with empty PATH, cycle, missing Git blob, malformed input and symlink controls |
| python3 invariant.py and node test_ui.cjs | Both 0, original controls and new structural rendering and Markdown assertions passed in the Node VM |
| python3 invariant.py --strict | 0, demo failures 0 → 1 → 0 |
| python3 invariant.py sample --refs TAG --strict -o ../work/m1/TAG.html | Individually substituted demo-base, demo-broken, demo-fixed returned 0, 1, 0 |
| Original dispatch command above | 0, 4 modules, 5 local edges, Missing, mailclient listed as an external candidate |
| python3 invariant.py ../work/m1/dispatch --strict -o ../work/m1/strict.html | 2, Missing, structural HTML retained |
| python3 invariant.py ../work/m1/invalid -o ../work/m1/invalid.html | 2, malformed JSON reported as Invalid, all four modules visible |
| python3 invariant.py . --refs ae789700 9e139690 -o ../work/m1/history.html | 0, two structural snapshots, 8 and 9 modules |
| sha256sum -c before in ../work/m1 and file listing | 0, four unchanged source files and no additions |
| git diff --check | 0 |

**Browser evidence** — Temporary Playwright script ../work/m1/browser.py used installed headless Chromium 156.0.8078.79 with networking disabled. Direct file navigation returned ERR_BLOCKED_BY_ADMINISTRATOR. Loaded the actual generated markup with set_content instead. Reusing a document retained script bindings, so each load now starts on a blank page. The final before and after runs returned 0. Reduced-motion 1366×768 PNGs for all three demo revisions were byte-identical. Confirmed the four-node map, disabled Data and baseline replay, module popup, Imports, 2D/3D, explosion, zoom, reset, Markdown download contents, 390-pixel width without horizontal overflow, invalid status and historical replay start/pause. No page errors or HTTP requests observed in the final run.

**Limits** — The independent fixture is synthetic. No upstream applications were executed. Direct file opening, physical target hardware, remote CI, large-scale performance and full release qualification remain unverified. The chat output directory was unavailable. A byte-matched report copy is in /workspace/shared/downloads/Invariant-Structural.html. No dependencies installed, remote publication, CI changes, tag changes or later milestones. Documentation commit reference can be resolved with git log -1 -S '## E03' -- docs/CODEX-EVIDENCE.md.

## E04 · Phase 3 · M2 only

**Request summary** — Investigate and test package-aware resolution before implementing it. Keep inspection static, expose import provenance, measure deterministic fixtures, verify the approved interface and generate a standalone nested-project example. Model variant and effort unknown. Starting commit 244a3a6, clean main and original scenario tags.

**Investigation** — Read AGENTS.md, the Phase 2 plans, M1 implementation and ledger. Baseline python3 -m unittest -q passed 17 tests. python3 invariant.py and node test_ui.cjs returned 0. A direct graph probe showed that aliased absolute imports, conditional imports and flat cycles worked. A sibling reference produced “relative import skipped”. The src/shop/core.py probe treated shop as external and import shop.missing misclassified a known local root. Dynamic calls produced no diagnostics. Proposed stable project paths, a separate import index, conservative ambiguity handling and site-level inspection before implementation. The accepted design is detailed in [design.md](design.md).

**Red tests** — a6ec9ef. python3 -m unittest -v test_resolver exited 1. Selected original lines follow. Counts include subtests. The absolute and alias control passed.

```text
test_absolute_alias_and_symbols (test_resolver.ResolverTests.test_absolute_alias_and_symbols) ... ok
test_collision (test_resolver.ResolverTests.test_collision) ... FAIL
test_git_disk_parity_encoding_and_symlinks (test_resolver.ResolverTests.test_git_disk_parity_encoding_and_symlinks) ... ERROR
test_provenance_and_conditional (test_resolver.ResolverTests.test_provenance_and_conditional) ... ERROR
Ran 9 tests in 0.167s
FAILED (failures=12, errors=2)
```

node test_ui.cjs exited 1 with “The input did not match the regular expression /inventory.py:2/”. During resolver work, an additional test showed a local namespace directory classified as an external candidate. Added an unsupported namespace category. Temporary logs were stored under ../work/m2.

**Implementation** — 95fbc58 added the resolver, encoding-aware Git and working-tree reads, tests and partial results. cc782e4 added import details, Markdown provenance and package labels. Visual review found an edge leaving the nested map and hard-to-read numbered initializer labels. Bounded the package curve and abbreviated initializer names. The ledger update is located by git log -1 -S '## E04' -- docs/CODEX-EVIDENCE.md.

### Verification

- python3 -m unittest -v returned 0 with 28 tests, including 11 resolver methods. The Git and disk fixture compared exact edges, diagnostic records, exclusions, Latin-1 and source bytes. Invalid syntax and an unknown encoding retained the valid subgraph with exit 2.
- python3 invariant.py, node test_ui.cjs and python3 invariant.py --strict returned 0. The Node VM checked original controls, empty selections, export, import locations, categories and distinct long-path labels. Individual strict runs with sample --refs demo-base, demo-broken and demo-fixed returned 0, 1 and 0 respectively.
- The four-module M1 dispatch fixture returned 0 normally and 2 under --strict. Malformed checks.json returned 2. python3 invariant.py . --refs ae789700 9e139690 -o ../work/m1/history.html returned 0.
- python3 invariant.py ../work/m2/ParcelDesk --source-root src -o ../work/m2/explicit.html returned 0. cmp confirmed an identical auto-root report. The synthetic fixture has eight modules and five hand-specified edges. Checkout uses orders.model and orders.service. Service uses orders.model and shipping.quote. Quote uses shipping.model. The standalone HTML copy at /workspace/shared/downloads/ParcelDesk.html matched the generated artifact.
- python3 ../work/m2/browser.py m2 returned 0 using installed Playwright and Chromium 156.0.8078.79 with networking disabled. Real browser checks covered eight visible nonintersecting label boxes at 1366×768 and 390×844, a relative site in the popup, Imports, a downloaded Markdown file with orders/service.py:2, structural controls, invalid capture, zoom, reset, explosion, 2D and historical replay. The original three reduced-motion screenshots were byte-identical to the M1 references. No page errors or HTTP requests observed. Used set_content because direct file navigation was blocked in M1. Direct file opening was not independently verified.

### Cloud measurements

Temporary driver python3 ../work/m2/measure.py, Debian 13 x86_64, AMD EPYC 7763 as reported by the VM, Python 3.12.14. Five fresh processes per size. perf_counter timed invariant.main() including working-tree analysis and report writing after importing Invariant. The maximum Linux resource.getrusage(RUSAGE_SELF).ru_maxrss includes interpreter memory. No browser or Git history was included. Each size uses one empty src/pkg initializer and N−1 numbered files, each importing json and up to two preceding siblings. The independent oracle checked exact edges on every run. SHA-256 matched across repeated HTML generations and input-file inventories were unchanged.

| Modules | Edges | Median ms | HTML bytes | Maximum RSS KiB |
|---:|---:|---:|---:|---:|
| 10 | 15 | 8.97 | 92702 | 13184 |
| 50 | 95 | 24.43 | 112742 | 13952 |
| 100 | 195 | 25.93 | 137793 | 14764 |
| 250 | 495 | 87.75 | 212943 | 16340 |

These synthetic measurements do not establish target laptop performance or upstream repository compatibility. No inspected application was executed. No package installation, CI changes, remote publishing or work on M3–M5.

## E05 · Phase 3 · M3 historical impact and replay

- **Prompt excerpts** — “I approve M2. Proceed with M3 only.” “Make Python the authoritative source of historical impact calculations.” “Every reported impact path must be supported by a consistent historical snapshot.”
- **Model and reasoning effort** — Exact variant and effort unknown.
- **Starting point** — Clean main at 6ccd70d, 19 commits. Reviewed project instructions, planning, design, evidence and implementation. Original Python suite passed 28 tests and the Node dashboard checks passed. Preserved screenshots of the prior dashboard. No new runtime dependencies.
- **Diagnosis and design** — invariant.analyze took the union of results from two calls to affected. The old view.html.in levels used just the current graph. A deleted seed disappeared from the replay. Presented a plan for independent snapshot searches, shared display coordinates, selectable historical paths and browser checks before editing. The [contract](HISTORY.md) specifies the semantics. A combined traversal could fabricate a route. The original Python union of results did not have that flaw.
- **Test first** — e97d737. On the original implementation, python3 -m unittest -v test_history exited 1. Existing cycle reachability passed. Four errors reported KeyError: 'impact' and one AttributeError: module 'invariant' has no attribute 'trace'. node test_ui.cjs exited 1 with TypeError: Cannot read properties of undefined (reading 'after'). Raw captures are in work/m3/red and red-node outside the repository. These are missing-contract failures. The actual visible mismatch was reproduced separately below.
- **Implementation** — 39fb7bc added the engine, batch blob reads and two further tests for empty trees and stage support. e5febe6 connected the report to the viewer and export. Updated the long-label test to exercise moduleLabels directly, since replacing only the edge map leaves an inconsistent v3 snapshot. Reset the active tab for the path test. Tests include independent traversal from C where only the old A imports B and only the new B imports C. Neither traversal reaches A. Equal shortest predecessors are kept without expanding all paths.
- **Review** — The sidebar shows the evidence beside the graph, with explicit previous/current labels and a reversible Focus path. Comparison includes historical nodes in the displayed count. Current excludes them. A dashed edge alone is context. Only a parent step in a phase supports a moving packet. The dashboard expresses potential static reachability. No business outcome is inferred from a missing import.

### Synthetic ParcelDesk History

Created six local commits outside Invariant with python3 fixture.py in ../work/m3. Used the M2 report and its own JavaScript levels function for the old replay count. The new column counts distinct paths across stages and phases.

| Ref | Commit | Current modules | Changed | Backend affected | M2 replay | M3 replay | M3 phases |
|---|---|---:|---:|---:|---:|---:|---|
| baseline | e31e759 | 7 | 0 | 0 | 0 | 0 | none |
| pricing | c1a97d9 | 7 | 1 | 3 | 3 | 3 | both |
| shipping | 6888a8d | 8 | 2 | 3 | 3 | 3 | previous then current |
| rollback | 41e0908 | 8 | 1 | 2 | 2 | 2 | both |
| deletion | c783225 | 7 | 1 | 3 | 0 | 3 | previous |
| recovery | 3ecdfdc | 7 | 1 | 2 | 2 | 2 | both |

Deletion leaves service importing the missing legacy module. Comparison shows eight identities. The previous route runs from shipping/legacy.py through orders/service.py to checkout.py. Recovery connects the service to shipping/rates.py. Both comparisons carry a warning because the unresolved snapshot participates in each. This fixture contains no checks.json.

### Commands and results

From /workspace/Invariant unless specified. Zero exits except the deliberate negative cases above and below.

- python3 -m unittest -v — 36 passed, including eight history tests. python3 invariant.py then node test_ui.cjs — seven groups passed, including camera, projection, replay, provenance, snapshot controls, Markdown and structural mode.
- python3 invariant.py --strict — 0 on the final restored revision. python3 invariant.py sample --refs "$ref" --strict -o "../work/m3/$ref.html" — demo-base 5d39ca5a returned 0, demo-broken a6bd292c returned 1, demo-fixed 223807bf returned 0. Seven modules each, failed checks 0, 1, 0.
- python3 invariant.py ../work/m1/dispatch --strict -o ../work/m3/strict.html — 2 for absent checks. python3 invariant.py ../work/m1/invalid -o ../work/m3/invalid.html — 2 for malformed checks. python3 invariant.py ../work/m2/ParcelDesk -o ../work/m3/structural.html — 0 for eight modules without checks.
- python3 invariant.py '../work/m3/ParcelDesk History' --refs baseline pricing shipping rollback deletion recovery -o ../work/m3/recheck.html — 0. cmp ../work/m3/recheck.html ../work/m3/Invariant-ParcelDesk-History.html — 0. git fsck --full and git diff --check passed. Fixture status clean. The fixture bundle verified with all six tags.
- python3 ../work/m3/check.py m2 — 0. Offline Playwright with real Chromium at 1366×768, 1920×1080 and 390×844. Managed browser blocked direct file navigation. Loaded generated HTML into about:blank with set_content. No HTTP(S) requests or page errors observed. Verified original demo load, snapshot filters, ghost selection, keyboard activation, import evidence, path focus/restore, no horizontal overflow in focus, reduced preference, motion off, play/pause, scrub, removed-edge packet, rapid switching, selection during playback, explode/assemble, drag interruption, reset, projection and actual downloaded Markdown. No claim of full accessibility certification.
- In ../work/m3, python3 verify_paths.py — 0. Checked distinct affected union, stage distances and snapshot-specific parent edges for all six revisions. In Chromium at scrub positions 0.1 and 0.9 the packet moved from about 6.6 SVG units from the legacy dependency to 6.6 from the service importer. python3 movie.py captured actual Chromium screencast frames. FFmpeg produced ParcelDesk-Replay.mp4, verified by ffprobe at 1366×768, 599 frames and 24.958 seconds. Eight new captures under screens and three prior captures before0.png through before2.png. These outputs are external to Git.

### Measurements and trade-offs

python3 ../work/m3/perf.py exited 0. Debian 13 x86_64 cloud VM, AMD EPYC 7763, Python 3.12.14, Node 24.22.3, headless Chromium 156.0.8078.79. Two Git revisions per size. Each module imports up to two preceding modules and only the first changes. All nodes reachable. Three fresh Python processes per case, median wall time around main after import, maximum Linux ru_maxrss for Python excluding Git children. Identical HTML hashes across trials, unchanged source hashes and clean fixture status.

| Modules | Backend ms | RSS KiB | HTML bytes | Load ms | Replay start ms | Callback gap ms | Camera ms | JS heap bytes |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 | 169.74 | 21264 | 124531 | 1246 | 229 | 89 | 84 | 3989492 |
| 100 | 97.71 | 21392 | 190172 | 1142 | 1017 | 17 | 75 | 2382160 |
| 250 | 151.76 | 21648 | 321524 | 1154 | 365 | 15 | 495 | 2179956 |

One offline browser sample per size at 1366×768. Load spans HTML transfer via set_content through the next animation callback. Replay start times synchronous toggleReplay. Gaps are medians of 13 callback intervals during replay. Camera times are medians of five ArrowRight calls through the next callback. CDP sampled used JS heap after reset. These metrics cannot establish rendered FPS, physical input latency, peak browser RAM or absence of leaks. No SVG child-list mutations or pending animation requests after a 600 ms idle sample at each size.

Earlier 100/250 callback gaps were 101/193 ms. Above 60 modules compact playback now skips particles and rebuilds at stage changes. A callback can occur without drawing. Startup at 100 and camera at 250 remain expensive. SVG rebuilds and label fitting still cost time. The noisy samples do not establish a uniform speedup. M2 measured a single working tree (100/250 at 25.93/87.75 ms), with different imports and no historical payload. No direct speed comparison or physical Celeron result is available.

The timeline uses a short active accent. Counts update immediately, and closing the inspector restores the panel immediately. Continuous sliding indicators, numeric interpolation and elaborate exit motion were deferred. The visual checks are engineering observations without user-study data. No inspected code was executed, no remote publication or tag changes were made, and M4/M5 and evidence policy remain outside this milestone.

## E06 · Phase 3 · M4 evidence integrity and strict CI

**Prompt excerpts** — “Proceed with M4 only.” “A successful report generation must never be confused with a verified business-rule pass.” “Do not automatically upgrade old observations into verified evidence by attaching a new fingerprint.”

**Context** — Clean main at 718231a, 23 prior commits. Reviewed AGENTS.md, the Phase 2 requirements, decisions, roadmap, strategy, product goals, design, history, earlier evidence, analyzer, dashboard and workflow. Exact model variant and reasoning effort unknown. No publication, dependency installation, inspected application execution or M5 work.

### Baseline and red controls

python3 -m unittest -v, python3 invariant.py and node test_ui.cjs returned 0. All 36 Python tests and seven Node groups passed. Saved the original report for comparison. The M3 default strict command returned 0. Temporary one-module CLI probes with --strict recorded 2 for an absent file, broken JSON and a missing sum actual. A passing legacy result, version 99, duplicate check IDs, an edit to the source and a changed definition that happened to give the same total all returned 0. The probes establish acceptance under the old policy, not a historical recovery. Old invariant.evidence ignored version and provenance. evaluate compared recorded arithmetic, main gated final mismatches and view.html.in presented those comparisons as passes. The old workflow required strict legacy success.

Presented the independent validation, digest, transition and report design before edits. Commit 404003b added tests first. python3 -m unittest -v test_evidence returned 1 on the original implementation. The 12 methods produced 27 failures and 3 errors including subtests. The existing two-sided range control passed. Selected real output follows.

```text
test_history (test_evidence.Evidence.test_history) ... ERROR
test_range_both_sides (test_evidence.Evidence.test_range_both_sides) ... ok
FAILED (failures=27, errors=3)
```

node test_ui.cjs returned 1 with “The input did not match the regular expression /Legacy unverified/.” The initial implementation left one failure for the absent capture helper. After the helper, 48 Python tests passed. Four additional review controls cover forbidden output, precision and manifest inconsistencies, required IDs across a gap and helper refusal of old captures.

### Decisions and implementation

- 7612542 introduced evidence.py and capture_evidence.py. Raw source bytes plus separately compared import roots avoid timestamp-only freshness claims. No retroactive upgrade. Changed metadata alone cannot prove that an observation was genuinely collected. The legacy evaluator remains callable. An invalid capture fails as a unit. Stale and legacy arithmetic remains labelled. See [v1](EVIDENCE.md).
- 0882957 added demo_evidence.py and the workflow changes. A fresh failure after the stale snapshot preserves adjacency before recovery. Automatically jumping across the stale revision could overstate the evidence. Temporary commits are recreated each run. No original tag moved.
- e4080da added the report v4 inspector, per-rule status, history comparison, shared Markdown text and Node v1 controls. Visual review found a resize could dismiss the inspector during a full-page screenshot. Preserve expansion on redraws and avoid height-only rerenders. The final browser script explicitly checks the inspector remains open. Only verified failures influence the module failure color. Disabled in-project analyzer output and tightened JSON, timestamp, root and manifest checks.
- The local archive includes the initial failures, final logs, original and new frames, downloaded Markdown and synthetic report. Paths below are relative to /workspace/Invariant. The separate working files and measurements are under ../work/m4.

### Final local verification

bash ../work/m4/run.sh exited 0 with errexit and pipefail. The exact local driver is included in the archive. Commands and statuses follow.

| Command | Observed exit and result |
|---|---|
| python3 -m unittest -v | 0, 52 tests passed including 16 evidence methods |
| python3 invariant.py | 0, original three captures labelled Legacy unverified |
| node test_ui.cjs | 0, seven original groups with corrected legacy assertions |
| python3 invariant.py sample --refs "$ref" --strict -o "../work/m4/$ref.html" | 2 individually for demo-base 5d39ca5a, demo-broken a6bd292c and demo-fixed 223807bf. All three legacy labels and nonempty files checked |
| python3 sample/capture.py piped to diff - sample/checks.json | 0, trusted sample capture matched |
| python3 demo_evidence.py -o ../work/m4/Invariant-Evidence-Intelligence.html | 0, strict prefixes 0, 1, 2, 1, 0 and malformed control 2 |
| node test_ui.cjs ../work/m4/Invariant-Evidence-Intelligence.html | 0, generated v1 dashboard and export assertions plus original groups |
| git diff --check and git fsck --full | both 0 |
| python3 invariant.py ../work/m4/example --strict -o ../work/m4/example.html | 0, complete invoice example in EVIDENCE.md |
| python3 -u ../work/m4/browser.py | 0, real Chromium, two widths, deliberate malformed control returned 2 |
| python3 invariant.py '../work/m3/ParcelDesk History' --refs baseline pricing shipping rollback deletion recovery -o ../work/m4/history-check/Invariant-ParcelDesk-History.html | 0, six structural revisions |
| python3 -u ../work/m4/history-check/check.py m4 | 0, M3 deletion, navigation, path, camera, replay, motion, export and mobile checks at 1366, 1920 and 390 pixels |

Final synthetic report revisions were baseline 85102edc, regression ccc42bf8, stale 245c7f03, recheck 8a28db0e and recovery 62d91ace. Fresh Tea counts were 3, 6, 6 and 3. Stale retained the earlier six. Inventory value stayed 5678. The regression exposed SKU-07, SKU-08 and SKU-10 with four potentially affected modules. The stale file was filters.py. The intermediate observation cannot support a transition. The fresh recheck and recovery share inputs and definitions. These are disposable synthetic commits, independent of the implementation repository.

Chromium 156.0.8078.79 blocked direct file navigation with net::ERR_BLOCKED_BY_ADMINISTRATOR. Used Playwright offline set_content after about:blank at 1366×768 and 390×844. All six states, three passing rules alongside one failure, regression, recheck, recovery, source comparison, keyboard inspector, reduced and disabled motion, active playback and real downloaded Markdown passed. No unexpected HTTP(S) requests or page errors observed. Eighteen PNGs include two M3 comparisons. The inspector uses the existing sidebar and native disclosure. Unverified snapshots omit success rings. No full accessibility certification is implied.

### Performance

Debian 13 cloud VM, AMD EPYC 7763, Python 3.12.14, Node 24.22.3, Git 2.56.1. python3 ../work/m4/measure.py exited 0. One source, ten rows, repeated sum rules with distinct IDs. Median of seven in-process measurements for classify on already supplied JSON and separately for main including disk I/O and HTML. Independent noisy samples can put the measured validation median above generation. Browser load spans transfer through the next animation callback. Opening measures the median of five disclosure clicks to the next callback with the same SVG element retained. One offline browser page per size at 1366×768, reduced motion.

| Rules | Validation ms | Generation ms | HTML bytes | Extra bytes vs absent | Load ms | Inspector ms |
|---:|---:|---:|---:|---:|---:|---:|
| absent | — | 2.462 | 107105 | 0 | 476 | 36 |
| 10 | 0.921 | 4.107 | 111138 | 4033 | 499 | 50 |
| 100 | 9.373 | 10.107 | 141649 | 34544 | 733 | 56 |
| 1000 | 64.338 | 59.028 | 450350 | 343245 | 1503 | 44 |

python3 ../work/m4/perf.py exited 0 using the M3 two-revision source-only fixtures and protocol. No SVG child changes or pending animation requests at the idle sample. HTML grew 4427 bytes per fixture compared with M3. Single-run callback timings vary. M3 100-module camera measured 75 ms and M4 measured 213 ms. An earlier M4 sample was 59 ms. The 250-module interaction remains expensive. Further work should profile SVG construction, label placement and large rule lists on physical hardware.

| Modules | Backend ms | Load ms | Replay startup ms | Callback gap ms | Camera ms |
|---:|---:|---:|---:|---:|---:|
| 25 | 53.83 | 1154 | 216 | 61 | 71 |
| 100 | 84.47 | 1141 | 189 | 18 | 213 |
| 250 | 111.77 | 1156 | 283 | 17 | 295 |

The cloud timings cannot establish physical N4020 performance, input-to-paint latency or sustained frame rate. The workflow now targets Python 3.11 and 3.12 and Node 22. Only the installed versions above were exercised locally. No hosted GitHub Actions run was attempted.

## E07 · Pre-M5 interaction and performance pass

**Request excerpts** — “Do not reset, overwrite or recreate the repository.” “Before release qualification, perform a dedicated optimization and visual refinement pass.” “Do not begin M5 release qualification yet.” Exact model variant and reasoning effort unknown.

**Recovery** — The original cloud machine initially failed startup. After reconnection, verified /workspace/Invariant on main at e08a247e75e315d4c73aa24c8a02ebddd2f6386c. Clean tree, complete 28-commit history, tags demo-base 5d39ca5a, demo-broken a6bd292c and demo-fixed 223807bf. Confirmed M1–M4 source, tests, design, planning and ledger through E06. git fsck --full passed. Before implementation, git bundle create with --all and git bundle verify preserved all refs. Verified each of the ZIP's 38 tracked files against disk and checked the embedded bundle byte for byte. Recovery files are outside Git at /workspace/shared/downloads/Invariant-Recovery-e08a247.zip and the adjacent .bundle. No checkout replacement or tag movement.

**Baseline** — bash ../work/m4/run.sh returned 0 including 52 Python tests, Node default and versioned scenarios, original strict legacy expectations, trusted capture diff and v1 controls. Saved baseline template, HTML and tests. python3 ../work/refine/gen.py before and python3 -u ../work/refine/bench.py before returned 0. Used real offline Chromium and saved before frames. This is an engineering walkthrough without user-study participants.

- New developer — the toolbar offered a camera reset without a clear fit explanation. Module names had no keyboard finder.
- Investigator — the expanded evidence section displaced recorded values below the fold. Dismissing a module and manually scanning labels took work. Kept the inspector collapsible and added direct lookup, connection previews and short path emphasis.
- Large repository — a 250-file chain rendered as a hairline. A single camera step replaced the SVG contents and per-node handlers. Selection also rebuilt the surrounding controls. The [profile](PERFORMANCE.md) separated projection, edges, node markup, DOM replacement and a forced layout read.
- Judge — the seven-module composition, observation states and comparison already conveyed the core example. Preserved the visual identity and added a real walkthrough instead of a new introductory sequence.

**Implementation** — f391795 retained compact paths and circles, delegated activation, folded large layouts and indexed supporting imports. bc7b100 added scoped keyboard search, connection previews, reduced motion selection and bounded feedback. The first real Enter test opened and immediately dismissed the inspected module. Preventing the Enter default action fixed it. The Node controls cover search scope, qualified paths, deleted modules, reduced completion and reset. No changes to the analyzer, evidence engine, capture producer, graph traversal or CI policy. No inspected application code executed. Only the project's trusted synthetic sample produced observations.

**Browser records** — The following drivers live under ../work/refine and are included with the review material. The tests use Playwright offline set_content with the standalone HTML. They do not establish direct file navigation or physical laptop performance. The reports use the same final template as the checkout. Compared the full template body from :root onwards after substituting the embedded JSON. All four paired benchmark payloads matched the originals byte for byte.

- python3 -u ../work/refine/check.py returned 0 at 1366×768, 1920×1080, 1280×720, 768×1024 and 390×844. Checked snapshot search, module selection, Focus path, restore, explosion, disclosure, stale and recovered outcomes, Markdown download, structural deletion, graph counts, retained layer identity, reset and motion off. No unexpected HTTP(S) requests or page errors in that suite.
- python3 -u ../work/refine/endure.py returned 0. [Endurance counts, heap and latency](PERFORMANCE.md) report both outliers and measurement limits.
- python3 -u ../work/refine/movie.py returned 0. Captured 262 Chromium screencast frames from the running report, using timed control functions. FFmpeg used the recorded timestamps for a 24 fps container. ffprobe verified 1366×768, 947 encoded frames, 39.458 seconds. Source frame delivery was uneven. This is a walkthrough, not a frame-rate measurement.
- The synthetic demo uses a9b8b578, 90a1a78c, 58ea0bc4, c8404b31 and 9dd81328 from its own temporary history. No new refs were added to the product repository. The separate six-revision ParcelDesk report was regenerated with refs baseline pricing shipping rollback deletion recovery.
- python3 ../work/refine/regen.py and python3 -u ../work/refine/paired.py before both returned 0. The latter reads both directories in alternating order. See PERFORMANCE.md and the raw generation and pair-log files. Compact camera, replay and selection medians improved. Initial load at 250 and 500, the 25-module camera and replay medians and the 250-module disclosure median warrant further investigation.
- bash ../work/refine/verify.sh returned 0 with pipefail. python3 -m unittest -v passed 52 tests. python3 invariant.py, node test_ui.cjs, python3 sample/capture.py piped to diff - sample/checks.json, python3 demo_evidence.py with external HTML output and node test_ui.cjs with that report all returned 0. The three original sample tags returned strict 2 with legacy labels. The trusted scenario runner checked 0, 1, 2, 1, 0 and malformed evidence 2. git diff --check and git fsck --full passed.
- python3 -u ../work/refine/more.py returned 0 with real pointer hover and selection, full replay and scrubbing, revision cancellation, compact SVG identity, search cycling and Escape, and two long colliding suffixes at desktop and mobile sizes. No page errors or unexpected HTTP(S) requests observed.

**Limits** — The verification tools are local drivers rather than hosted CI. The workspace output folder for chat links was inaccessible. The review ZIP, standalone report, video, Git bundles and checksums are in /workspace/shared/downloads. Hosted CI, physical target-machine checks and release qualification remain outstanding. No remote publication or M5 implementation.

## E08 · M5 local release qualification

User excerpt — “Establish manually verified expected dependency relationships before examining analyzer output.” Input d8f8cf8. Model selector and reasoning settings unknown. The owner supplied the hardware smoke results recorded in 28780c9. The independent controls and self-history are in 10a8f8b. See [qualification](RELEASE-QUALIFICATION.md), [validation](REAL-WORLD-VALIDATION.md) and [timings](PERFORMANCE.md).

Earlier tests exposed mandatory capture handling at e6ece69 and missing legacy status in the M4 UI. M1 added structural output and M4 made unverified observations explicit. During M5, two apparent Requests misses came from comparing multiline imports to one line. The corrected full-span check passed. A browser text check initially reused an existing page context across reports. Starting with a blank page isolated their globals and the check passed. No product correction was required. Repeated load observations supported retaining the current renderer.

Local drivers and logs under /workspace/work/m5 include controls, inspect_runs.py, qa.log, repeat.log, measure.py, times, browser.py, check.py and textcheck.py. These use development-only browser tooling. Third-party reports and source stay outside the candidate. Hosted baseline success supersedes the earlier open CI note only for d8f8cf8. No candidate publication or tag.

## E09 · M5B frontend engineering

User excerpt — “This phase explicitly authorizes frontend source implementation and visual refinement.” Input 7c6e977. Selector and reasoning settings unknown. The scope inventory is ab9bab6. The report changes are 6fa72ab. The static build and entry point are 5b91d49 and 880b50e. The original ignore pattern covered all HTML, so the site entry now has a narrow exception.

Node caught a name collision between the command opener and the existing SVG palette. Chromium then exposed Enter activating the restored trigger twice. Renamed the opener, prevented the default Enter action and added a check for a closed dialog. Visual review led to a condensed search row and larger phone labels. See [M5B](M5B.md) for build instructions and [performance](PERFORMANCE.md) for mixed timing results. The visual review includes the pre-change dashboard captures from M5, browser screenshots, runtime logs and a real Chromium screencast. The six-revision analysis still ends at d8f8cf8. No remote changes.

## E12 · Local pull request impact reports

The RC2 review and owner observations live in local Git notes E10–E11 on 7a0d103. This separate feature branch started at that clean commit. User excerpt — “Do not execute untrusted PR code.” Model selector and reasoning effort unknown. No remote changes.

- Baseline — `bash ../work/pr/run.sh baseline` ran 52 Python tests in 9.424 s and passed the legacy and verified dashboard checks. The local wrapper runs the commands below with separate output folders and fail-fast shell settings.
- Red controls — `python3 -m unittest -v test_pr_impact` failed all seven initial cases in a8f3d28 because the entry point was absent. The first implementation passed six. A filename with angle brackets remained literal inside a code span. Escaping those characters as well as backticks and control characters made the bounded summary test pass.
- Implementation — 1ad54bb shares the analyzer, renderer and failure policy. 2de88aa adds the opt-in Actions template and tests a shallow clone against a local refs/pull/42/head. The fixture replaces the analyzer on the contributor branch. The base tool still runs, and a moved ref fails the SHA check. No contributor checkout, dependency installation or comments. 0996505 explains empty graphs and adds further evidence controls. b4c9161 contains the installation guide and sample.
- Review fixture — `python3 ../work/pr/browser.py` used a temporary main and feature/fees history. From 9b43548 to eadc078, rates.py reached invoice.py and then checkout.py. The legacy.py → audit.py path existed only on the base side. Both captures were missing. Offline Chromium at 1366×768 and 390×844 exercised this report, a syntax error, unchanged Python and no Python, checking overflow, page errors and unexpected requests. The example also exercised reduced-motion replay, path inspection and Markdown download. Screenshot inspection revealed an unexplained empty map, prompting the new empty-state text.
- Workflow validation — `../work/pr/actionlint .github/workflows/check.yml examples/pr-impact.yml` passed with actionlint 1.7.7. `python3 ../work/pr/install.py` compared the guide's YAML byte for byte, parsed it with PyYAML, syntax-checked run blocks with Bash, installed the documented files into a temporary project and ran the fetch and review blocks against a local pull ref. It produced a readable summary and standalone HTML. These workspace-only drivers are supplemental. The committed unittest exercises the fork simulation without PyYAML.
- Frontend regression — `python3 pages/build.py "$d/Invariant-Evidence-Intelligence.html" "$d/self.html" "$d/site"` and `python3 pages/verify.py "$d/site" "$d/screens"` passed at 1366, 390, 768, 1280 and 1920 pixels with d set to ../work/pr/final. No animation changes.

The new template has **only local verification**. Hosted action execution, fork approval policy, runner permissions, job-summary rendering and artifact download remain unverified. The prior RC2 hosted runs do not cover these commits.

### Reproduce the regression suite from a trusted checkout

```bash
set -eo pipefail
d=$(mktemp -d)
python3 -m unittest -v
python3 invariant.py
node test_ui.cjs
for ref in demo-base demo-broken demo-fixed; do
  code=0
  python3 invariant.py sample --refs "$ref" --strict -o "$d/$ref.html" > "$d/$ref.log" || code=$?
  test "$code" = 2
  grep -F 'Legacy unverified' "$d/$ref.log"
  test -s "$d/$ref.html"
done
python3 sample/capture.py | diff - sample/checks.json
python3 demo_evidence.py -o "$d/Invariant-Evidence-Intelligence.html"
node test_ui.cjs "$d/Invariant-Evidence-Intelligence.html"
git diff --check
git fsck --full
```

Final run — `bash ../work/pr/run.sh final` passed 64 Python tests in 14.159 s, including 12 PR cases. Nine default Node groups and the additional verified-demo assertions passed. All three legacy strict exits were 2. The trusted sample matched and the synthetic strict sequence passed. Git fsck returned success with the same dangling e116cd7 temporary PR merge object seen at baseline. No objects were pruned.

## E13 · Hosted PR impact verification

[PR #3](https://github.com/raizel0213/Invariant/pull/3) compares main at
`43f403e5870f3f4394465be76aa9bd0f8c758f93` with the feature branch, including
the earlier RC2 work. The vendored example alone could not trigger Actions.
Since main lacks the analyzer, the active workflow separately checks out
reviewed analyzer `082dbbf3fedda5c098e8a424890eebc528f5e161`. Review any
future changes to that pin. The impact job reads PR objects without checking
out the head. The separate regression jobs execute candidate tests.

- Repeated the E12 sequence with `bash ../work/pr/run.sh host`. All 64 Python
  tests passed in 13.922 s, along with nine Node groups, demo assertions,
  legacy strict exits, sample comparison and synthetic gates.
  `../work/pr/actionlint .github/workflows/*.yml` passed.
- For head `2a5568283a72fe22c0b75baef041f79d302977b4`, the
  [impact run](https://github.com/raizel0213/Invariant/actions/runs/53102778075)
  passed. Logs showed read-only Contents and Metadata. The [push](https://github.com/raizel0213/Invariant/actions/runs/53102763342)
  and [PR](https://github.com/raizel0213/Invariant/actions/runs/53102778038)
  matrices passed on Python 3.11 and 3.12.
- Downloaded artifact 18387032780, ran `unzip -tq` and compared both entries
  with `cmp` against isolated local regeneration using the same analyzer
  and revisions. Both matched. SHA-256 for Invariant-PR.html was
  `2cf5d14053f30bd966ec701576bcf121107056cc06190c4f1ace39dfdc4c3565`
  and impact.md was `ee654e65210790d411cc90b1d64ca7ac11ae3770a8a817f32a3df01933e79f1c`.
- Reviewed the Markdown sent to the job summary. One modified module, four
  added, none deleted, six direct dependents per snapshot and no indirect
  dependents. Both snapshots lacked root checks.json. No business verdict.
  Offline Chromium at 1366×768 and 390×844 with reduced motion showed
  21 nodes. Replay and inspecting the path to capture_evidence.py worked
  without JS errors.

This was a same-repository PR. Fork configuration was tested locally only.
GitHub's rendered Markdown layout was not independently inspected. Artifacts
expire after seven days. A follow-up comparison checks the job summary file
directly against the Markdown before upload.
