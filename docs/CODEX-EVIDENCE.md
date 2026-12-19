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
