# Four-week engineering roadmap

One developer, 20 working days. These are planning estimates, not elapsed effort. Reserve 17 days for P0 and three for defects, hardware access and submission preparation. S means a bounded change, M spans a few components and L crosses data and UI boundaries. [Requirement IDs](REQUIREMENTS.md) map to [test cases](TEST-STRATEGY.md). End each milestone with reviewable commits, test results, limitations and a [ledger entry](CODEX-EVIDENCE.md). Keep the main branch usable between milestones.

| Milestone | Window and estimate | Depends on | Requirements | Completion gate |
|---|---|---|---|---|
| M1 · P0 · Structural reports without observations | Week 1, 3 days, M | Planning approval | F01, F09, F10, N01, C01 | Establish 0.4 reference frames and controls first. Split source acquisition from optional capture loading in invariant.py. Handle zero checks across view.html.in and export. Run T01, T09 missing case, T10, T13 and T17 working case. |
| M2 · P0 · Package-aware indexing | Week 1, 2 days, M | M1 | F02, F03 | Unify Git and disk naming and exclusions. Pass T02–T03 and freeze independent expected edges before reviewing outputs. |
| M3 · P0 · Historical graph contract | Week 2, 4 days, L | M2 | F04, F05, N03 | Replace duplicated reachability in affected() and levels() with the shared snapshot contract. Pass T04–T05 and T15, plus the original camera and replay controls. |
| M4 · P0 · Matched observations and strict CI | Weeks 2–3, 4 days, L | M1, M3 | F06, F07, F08, F09, C02 | Implement validation, fingerprints, transitions and exit precedence. Pair legacy status and workflow changes in one milestone. Pass T06–T09 and T18 with new matched scenarios. |
| M5 · P0 · Release qualification | Weeks 3–4, 4 days, L | M1–M4 | F10, N01, N02, N03, N04, C01, C02 | Run the full P0 matrix, including independent projects, hardware and offline browser checks. Collect CI evidence when authorized and available. Package and rehearse from a clean restore. |
| M6 · P1 · Investigation aids | After P0, 2–4 days, M | M3–M5 | F11, N05 | Only if spare time remains. T11 and T19 must pass without visual regressions. |
| M7 · P2 · Research | After challenge, 2 days for evaluation only, L for potential implementation | M5 | F12 | T12 feasibility note and explicit decision before any expansion. |

## Sequencing and risks

Start with M1 because a missing capture currently stops analyze() before the map can render. A working source-only path forces correct empty-state handling in the CLI, HTML and export. It also supplies the independent-repository baseline for package and history work. Avoid a large refactor before that baseline.

During week 1, identify two pinned independent projects, secure target hardware access and record the available CI and browser environments. Run small performance smoke checks from M1 onward. Start release notes and evidence collection immediately. Leave the final week for measured results and corrective work.

If time slips, cut M6 and M7 first. Defer broad backend reorganization, new rule types, automated history search and richer exploded-view semantics. If a P0 gate remains blocked, publish no unsupported readiness claim. Record the missing evidence and request a scope decision. Remote activity requires separate authorization. This plan authorizes no implementation or publication.
