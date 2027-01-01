# M5 release qualification

## External evidence at d8f8cf8

The project owner independently cloned the public repository on an ASUS VivoBook X515MA with Intel Celeron N4020, Intel UHD Graphics 600, 4 GB RAM, Arch Linux and a 1366×768 display. With Python 3.14.10 and Node.js 26.15.1 the owner reported successful demo generation, direct local opening and dashboard functionality, 52 Python tests passing in 7.120 seconds, all eight Node groups passing, HEAD d8f8cf8, 31 commits and a clean working tree.

    python3 demo_evidence.py -o Invariant-Refined.html
    xdg-open Invariant-Refined.html
    python3 -m unittest -v
    python3 invariant.py
    node test_ui.cjs
    git rev-parse --short HEAD
    git rev-list --count HEAD
    git status --short

No physical-device interaction timings or memory measurements were supplied. [Hosted CI](https://github.com/raizel0213/Invariant/actions/runs/50735770910) passed Python 3.11 and 3.12 on this baseline. These results predate the local candidate.

## Local candidate decision

GO for local review. NO-GO for publication under the [planned release gates](TEST-STRATEGY.md). Runtime, tests, workflow and design remain at the qualified baseline. No remote candidate run has been requested.

| Environment | Result and scope |
|---|---|
| GitHub Actions, Python 3.11 and 3.12 | Baseline jobs passed at the linked run |
| Debian cloud, Python 3.12.14, Git 2.56.1, Node 24.22.3 | Clean public clone, 52 Python tests in 9.878 s and all eight default dashboard groups passed. Additional verified demo assertions passed |
| Chromium 156.0.8078.79 headless | Offline HTML content passed at 1366×768, 1920×1080, 1280×720, 768×1024 and 390×844. Managed browser blocked direct file URLs |
| Arch laptop | Owner results above. Browser version unknown |

The clean clone from https://github.com/raizel0213/Invariant.git had 31 commits at d8f8cf872a8c09257d763d77332708d0cb05d5c8. Git fsck passed. The three lightweight tags matched local targets 5d39ca5, a6bd292 and 223807b in base, broken and fixed order. Original capture output matched sample/checks.json. All three strict exits were 2. The disposable demo checked 0, 1, 2, 1, 0 for baseline through recovery and 2 for malformed JSON. Tests cover required IDs, invalid evidence precedence, cycles, removed paths, previous/current separation and package ambiguity.

A separately extracted git archive source ZIP generated the synthetic demo and a 17-file structural map with python3 -S. Git is needed for the temporary demo repository even without source history. Only a full clone or bundled history can reproduce the legacy comparison. The previous README used an obsolete bundle name and described tags as annotated. Both were corrected.

Browser checks used offline set_content. At desktop and phone widths the suite checked six evidence states, keyboard disclosure and downloaded Markdown content. The wider matrix exercised keyboard search, path focus, deletion, exploded view, reduced or disabled motion, 250 modules and 497 edges, horizontal overflow and recovery export. A retained ParcelDesk fixture tested history controls. The independent and self reports also rendered across all supplied snapshots. No screen-reader or full accessibility conformance assessment was performed.

The serializer escapes less-than signs before embedding JSON. The UI escapes displayed text and Markdown metacharacters. A supplemental check preserved angle brackets and ampersands in a synthetic filename and commit title, then verified a synthetic rule label in the rendered UI and downloaded Markdown. This is bounded correctness evidence. Treat reports as sensitive. Inspect stable source copies and use trusted local Git configuration for history. No third-party project code ran.

## Remaining work

- **Release blocking** — Run T14 on the named physical machine and obtain green hosted jobs at the approved candidate commit. The owner smoke run and cloud timings cover different workloads.
- **Important but deferrable** — Investigate occasional large graph stalls, qualify other browsers and assistive technology, and review single-root misses when interpreting reports.
- **Cosmetic** — Review long labels in crowded exploded views. No confirmed cosmetic blocker.
- **Future enhancement** — Evaluate multiple roots and runtime alias diagnostics as separate research.

For competition submission, confirm current eligibility, deadlines, required links, video format and attribution against the live rules. Prepare a short demonstration of the regression, recovery and independent scan. Review public artifacts for embedded data and permissions. Obtain owner approval before publishing or submitting. No competition form was sent.
