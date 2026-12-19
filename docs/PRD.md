# Invariant | Product requirements

Phase 2 planning baseline for a solo, four-week competition release. The 0.4 README describes the starting product. This plan describes intended behavior. [Requirements](REQUIREMENTS.md) define acceptance and [the roadmap](ROADMAP.md) defines delivery order.

## Problem

A maintainer reviewing a change needs to know which modules depend on it, what changed since the last observation and whether recorded outcomes still satisfy business rules. Today 0.4 requires a capture even to inspect imports. A missing capture hides useful structural information, while an outdated one can give false reassurance. Deleting a module can also erase its route from the replay.

## Users and journeys

| User and question | Journey | Successful outcome |
|---|---|---|
| Python maintainer exploring an unfamiliar codebase | Point the CLI at a local source root without Git or checks.json. Select a module and inspect its imports, dependents and unresolved references. | A portable offline map opens. The maintainer can see analysis gaps and that no business observation was supplied. |
| Reviewer assessing a change | Supply two ordered Git refs, optionally followed by the working tree. Inspect changes, replay outward from changed modules and follow an edge back to its revision. | Added, removed and surviving dependencies are explained. The affected count reconciles with the replay. |
| Test owner investigating a regression | Supply compatible observations for a baseline, a failure and a fix. Compare row IDs, expected values, rule definitions and source changes. Export the selected result. | The owner can distinguish verified recovery from changed expectations, stale observations or a disappeared check. |
| Developer maintaining CI | Choose report-only or strict evaluation. Read the exit status and open the same report without a server. | A successful structural scan cannot be mistaken for a successful evidence gate. |

## Release scope

Three capabilities share one snapshot format. Structural analysis works alone. Historical analysis compares user-selected snapshots. Business investigation adds the existing filter, sum, unique and range rules when evidence permits. Keep the approved 0.4 map, 2D mode, camera, replay, explosion, animations, fonts and offline export. Update status text inside existing surfaces where truthfulness requires it.

The analyzer reads source, Git objects and supplied data. It never runs inspected code, tests, build scripts or capture producers. A trusted producer outside the analyzer owns observations. A static path indicates potential exposure. A matched observation establishes a recorded rule outcome. Neither establishes which change caused it.

## Success measures

All are release targets. No measurement is claimed here.

- Generate a useful map for two pinned independent Python projects without captures, with all predeclared local edges and unresolved cases accounted for.
- Reconcile every replayed node and edge against backend snapshots for deletion, rewiring, cycles and multiple changes. Zero unexplained affected paths.
- Show zero verified passes across the missing, invalid, stale and legacy controls. Demonstrate a verified pass → failure → recovery with constant inputs and rules.
- Preserve the seven-module, eight-edge roastery and three original tags. Show all four affected modules and the three unexpected IDs in the broken observation.
- Pass the release checks in [the test strategy](TEST-STRATEGY.md), including offline Chromium at 1366×768, the proposed resource budgets and reproducible packaging. Record actual results and gaps in [the ledger](CODEX-EVIDENCE.md).

## Non-goals and deferrals

No automatic business-rule discovery, runtime tracing, causal verdicts, arbitrary code evaluation, framework emulation, hosted service, mandatory AI API or new visual design. Function-level and framework-specific analysis require separate evaluation after the challenge. See [decisions](DECISIONS.md) for trade-offs.
