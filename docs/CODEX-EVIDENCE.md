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
