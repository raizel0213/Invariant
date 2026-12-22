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
