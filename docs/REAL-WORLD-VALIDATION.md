# Independent validation at d8f8cf8

Two unrelated public projects use conventional src packages. Both checkouts were isolated from Invariant. From the parent directory run python3 -S Invariant/invariant.py click -o click.html and repeat with requests. No project installs, imports or test runs. Each standalone report stays outside the release because it contains third-party material. Both showed Missing, with no business verdict.

| Repository and exact revision | Python files | Distinct directed edges | Local records (absolute + relative) | Ambiguous | Unresolved | Dynamic |
|---|---:|---:|---:|---:|---:|---:|
| https://github.com/pallets/click at 656c391b60c93f2cb052967f7e9c66a8d678900d | 91 | 157 | 132 + 179 | 0 | 0 | 1 |
| https://github.com/psf/requests at 76dfda3dbbe33933fa68700320ad889a3b97aa6a | 37 | 100 | 28 + 84 | 0 | 7 | 2 |

The inferred root was src for both. Counts include Python outside that root. Click includes src/click, examples, tests and docs. Requests includes src/requests, tests, docs, ext and setup.py. Each checkout had the same HEAD, clean status and SHA-256 manifest of all regular files outside .git before and after. Repeated sites can produce one edge. External candidates (48 and 63 records respectively) are separate from unresolved locals.

## Frozen controls

Before scanning, read direct imports and record expected edges below. Within each src package, each row names a source module and line-to-target pairs without .py. Zero denotes an expected absent edge after inspecting all imports in that module.

```
click
_termui_impl 22:_compat 29:exceptions 30:utils
_textwrap 7:_compat 0:core 0:decorators
_winconsole 33:_compat
core 27:_base_utils 28:_utils 30:exceptions 41:formatting 43:globals 45:termui 48:utils
decorators 8:core 14:globals 15:utils
exceptions 8:_compat 9:globals 10:utils
formatting 7:_base_utils 8:_compat
shell_completion 9:core 16:utils
requests
_internal_utils 11:compat 0:adapters 0:auth
adapters 36:auth 37:compat 38:cookies 39:exceptions 51:models 52:structures 53:utils 77:_types
api 16:models
auth 19:_internal_utils 20:compat 21:cookies 22:utils
cookies 19:_internal_utils 20:_types 21:compat
exceptions 14:compat
models 39:_internal_utils 40:auth
```

All 22 Click and 20 Requests positive edges matched, including source, relative-local classification, line, target and statement text at the source location. Both negatives per project stayed absent. Zero sampled false positives and false negatives. Two initial provenance comparisons at adapters.py lines 39 and 53 compared multiline statements with a single line. Comparing the complete source spans resolved both without product changes.

This convenience sample covers direct relative imports, with only two negative pairs per project. It cannot estimate overall precision or recall. Click's examples/complex/complex/cli.py line 42 uses dynamic loading. Requests reports dynamic loading in compat.py and packages.py. Its six unresolved relative sites are in tests/test_lowlevel.py line 9, test_requests.py lines 57–60 and test_utils.py line 47 outside src. The seventh is requests.packages.urllib3.poolmanager at test_requests.py line 97. A single import root and static lookup cannot establish runtime aliasing. These gaps remain outside the scored sample.

## Self-analysis

Run from a full Invariant checkout with the HTML destination outside it.

    python3 invariant.py . --refs 55e4419 244a3a6 6ccd70d 718231a e08a247 d8f8cf8 -o ../Invariant-Self-Analysis.html

All six refs were checked against the main log. This uses one analyzer across historical source snapshots. The nested sample capture does not supply root evidence. All six are Missing. The root map counts sample files but misses their sibling imports when the sample directory is not the import root.

| Revision | Modules / edges | Structural change |
|---|---|---|
| 55e4419 | 9 / 1 | Only test_invariant imports invariant in the resolved graph |
| 244a3a6 | 9 / 1 | M1 edits those two files to support structural scans |
| 6ccd70d | 11 / 3 | M2 adds import_resolver and test_resolver |
| 718231a | 13 / 5 | M3 adds impact and test_history |
| e08a247 | 17 / 13 | M4 adds evidence, capture_evidence, demo_evidence and test_evidence |
| d8f8cf8 | 17 / 13 | Browser optimizations leave Python contents unchanged |

No resolved relationship or module disappeared between selected snapshots. Follow reverse imports from impact.py through invariant.py to test_resolver.py at M3. At M4 evidence.py reaches capture_evidence.py and then demo_evidence.py. Multiple files changed together so a shortest replay may start at a nearer changed file. These paths show potential dependents only. Intermediate edits between snapshots are invisible.
