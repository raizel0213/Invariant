# Build log · 19 December 2026
First working increment. The competition's exact eight lifecycle labels and evidence template have not been verified. This log preserves work done in this session.

User goal — combine analysis, testing, change impact and regression history in one useful developer tool for a modest laptop.
Codex work — scoped a Python-first CLI, designed an offline browser report, built a synthetic project, captured three revisions, implemented rules and static analysis, and authored local tests and a GitHub Actions workflow.
Model and effort — the exact selected model variant and reasoning setting were not displayed to the agent. Add original session evidence if available. Do not infer model switches.
Decision — a recorded dataset keeps the demo reproducible and avoids executing third-party repositories. Tradeoff: a project must export its own observations.

## Reproduce the evidence
Use a full clone including tags. The fixture history is visible with git log --oneline -- sample. Compare demo-base and demo-broken with git diff demo-base demo-broken -- sample/filters.py. Compare demo-broken and demo-fixed the same way.

    python3 invariant.py sample --refs demo-base demo-broken --strict -o failure.html
    python3 invariant.py --strict
    python3 -m unittest -v
    node test_ui.cjs

The first command is expected to exit 1. The second exits 0 and opens the dashboard by default at the intermediate failure when viewed. The Tea rule rejects three extra IDs. Test coverage includes equal counts with different IDs, duplicate output, invalid numbers, cyclic imports, a negative stock and a wrong total. Local checks passed. The dashboard script and Markdown export were exercised under Node with a simulated document. Chrome rendering remains unverified because the local Chromium binary was missing and the separate browser could not access the preview. The CI workflow has not run on a remote.

## 0.2 — investigation view
User feedback prompted a redesign. The impact map and rule evidence now share the main screen, with stable node ordering between revisions with unchanged imports. Rendered the generated SVG locally and revised the node order to remove a distracting crossover. Browser layout verification remains outstanding. Ran the unit suite and Node dashboard logic tests.

## 0.3 — 3D impact explorer
Implemented a perspective camera with depth ordering and projected faces, a manual 2D switch, optional orbit animation, module inspection and a compact layout. Included Inter subsets with the SIL Open Font License for offline use. Verified desktop and phone SVG output with librsvg. Extended the Node tests to check 16 camera views, zoom limits, reset, flat mode and inspection. No full browser validation in this environment.

## 0.4 — Interactive impact replay
Added reverse import traversal, timeline controls and an exploded module view. Tested playback, pause, scrubbing, layer separation, reset and the unchanged baseline using the Node VM harness. Rendered sample SVG frames separately with librsvg. Browser interaction and physical laptop performance remain unverified. Model and reasoning setting were unavailable.
