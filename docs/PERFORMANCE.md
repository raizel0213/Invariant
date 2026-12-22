# Pre-M5 browser and rendering measurements

## Scope and method

These are engineering samples on a shared Debian 13 x86_64 VM reporting AMD EPYC 7763, two CPUs of quota, Python 3.12.14, Node 24.22.3 and headless Chromium 156.0.8078.79. The machine was under variable load. The numbers do not qualify the physical N4020, Intel UHD 600 or 4 GB configuration. No hosted run is implied.

The review archive contains the measurement drivers and logs from ../work/refine relative to the product checkout. The drivers use the existing Playwright, Chromium and FFmpeg tools for review only. Paths reflect the shared workspace. For repeatable graph inputs, gen.py creates or reuses local two-commit fixtures under ../work/m3/benchN. Module m000.py starts empty and changes to price=100 with a terminating newline. Every other numbered module imports the preceding one or two. The selected refs are HEAD~1 and HEAD. All N modules are reachable. The generator checks the working sources and Git status and compares repeated report hashes. For each size the before and after reports had byte-identical embedded analytical payloads.

Before editing, bench.py before profiled the original dashboard. In five 250-module calls the median projection phase was 1 ms, edge markup 8 ms and node markup including labels 4 ms. The entire draw string took a median 12 ms. Replacing world.innerHTML took 66 ms and a subsequent forced geometry read took 138 ms. These instrumented section medians are rounded separately. The read includes pending layout and is a diagnostic barrier, not part of normal paint. The DOM snapshot after collection had 532 listeners. This and the screenshot of a nearly invisible horizontal line motivated the new layout, event delegation and compact SVG updates. The small scene keeps its detailed renderer. Avoiding repeated geometry DOM work had higher priority than caching trigonometry.

The paired measurements use both templates on identical inputs. regen.py used the same analyzer, switched template directories and timed five calls to main per version and size, including Git subprocesses and output replacement but excluding interpreter startup. Generation samples overlapped video encoding. The Python backend was unchanged. The report grew by 9,868 bytes at each size. Do not infer a backend slowdown or speedup from these noisy timings.

paired.py before loaded each version in a separate offline 1366×768 Playwright page, alternating version order by fixture size. There is one initialization sample per page covering transfer by set_content through the first callback after load. The driver times five ArrowRight updates, five selections, five revision switches, five alternating inspector disclosures and five replay starts per page. Selection includes the inspector and takes the first five sorted modules. Camera, selection, revision and disclosure time through the next animation callback. Replay startup times the synchronous toggleReplay call. Callback latency is a proxy, not physical input-to-paint time. A maximum of five measurements is only an observed tail. The short camera sequence and repeated revisions are correlated. Initial loads include VM warmup. Browser memory is CDP used JS heap after collection, not peak browser RSS. Listener and node counts are document-wide CDP samples. A 600 ms idle observer on SVG child and attribute changes and the pending animation request flag check for unnecessary work after reset.

## Endurance

endure.py ran five batches on the seven-module verified demo. Each batch comprised ten inspections, six switches and four rounds of explosion, zoom, reset, full replay start interrupted by revision change, motion-off completion and state checks. Across the run there were 50 selections, 30 scheduled switches plus the mid-replay switches, 20 explosion toggles, 20 zoom/reset rounds, 20 interrupted full-motion starts and 20 complete immediate replays. This exercises cancellation and completion, not twenty uninterrupted real-time animations. Active replay and scrubbing were also exercised separately. With the viewport suite partially concurrent, one selection took 1,070 ms. No crash, page error, stale state assertion or freeze requiring intervention occurred.

| Synchronous action | Count | Median ms | Nearest-rank p95 ms | Max ms |
|---|---:|---:|---:|---:|
| Selection | 50 | 72.5 | 494 | 1070 |
| Revision | 30 | 69.5 | 191 | 498 |
| Explode or assemble | 20 | 90.5 | 196 | 270 |
| Immediate replay | 20 | 61 | 189 | 280 |

After each batch and forced collection Chromium reported one document, 1,020 nodes and 48 event listeners, the same counts as before the batches. Sampled JS heap in bytes was 1,072,596 → 1,219,124 → 1,396,944 → 1,408,436 → 1,413,848 → 1,415,092. Growth slowed. This short run cannot rule out retention over a longer session.

## Paired results

Times are median / maximum milliseconds except single-load ms. Before is e08a247. After is the refined renderer. Zero idle mutation batches and zero pending frame requests were observed in all eight samples.

| Modules | Version | Generate | HTML bytes | Load | Replay | Camera | Select | Disclosure | Revision |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 | before | 240.2 / 479.98 | 128958 | 3356 | 162 / 694 | 129 / 639 | 282 / 464 | 136 / 1552 | 243 / 574 |
| 25 | after | 657.53 / 1292.91 | 138826 | 1131 | 225 / 239 | 146 / 350 | 149 / 319 | 54 / 68 | 168 / 354 |
| 100 | before | 451.05 / 554.54 | 194599 | 2876 | 331 / 655 | 344 / 419 | 468 / 845 | 93 / 188 | 267 / 939 |
| 100 | after | 493.08 / 1115.69 | 204467 | 2207 | 14 / 96 | 91 / 141 | 150 / 294 | 15 / 106 | 85 / 192 |
| 250 | before | 870.76 / 1206.21 | 325951 | 4009 | 1081 / 1637 | 233 / 1585 | 546 / 703 | 51 / 251 | 429 / 949 |
| 250 | after | 1006.06 / 1216.69 | 335819 | 6099 | 13 / 23 | 135 / 366 | 37 / 82 | 97 / 235 | 89 / 111 |
| 500 | before | 831.64 / 1156.56 | 545201 | 2509 | 660 / 1057 | 631 / 1398 | 520 / 1060 | 281 / 614 | 386 / 848 |
| 500 | after | 815.17 / 1211.02 | 555069 | 4595 | 27 / 90 | 123 / 337 | 47 / 106 | 46 / 136 | 289 / 422 |

| Modules | Version | DOM elements | CDP nodes | Listeners | JS heap bytes |
|---:|---|---:|---:|---:|---:|
| 25 | before | 1155 | 2032 | 82 | 1349628 |
| 25 | after | 1162 | 2051 | 41 | 1209176 |
| 100 | before | 2135 | 3702 | 232 | 1331976 |
| 100 | after | 652 | 835 | 41 | 1271376 |
| 250 | before | 4985 | 8652 | 532 | 1493652 |
| 250 | after | 1252 | 1435 | 41 | 1464324 |
| 500 | before | 9735 | 16902 | 1032 | 1763088 |
| 500 | after | 2252 | 2435 | 41 | 1776768 |

Median replay startup, camera movement and module selection improved in all three compact sizes. Listener counts stayed at 41 on these structural pages. The 25-module path still builds detailed geometry, and replay and camera medians rose there. The 250-module disclosure median also rose. Initial loads regressed at 250 and 500, and sampled heap at 500 increased slightly. A single page load cannot isolate VM variance from cost of the new layout. The high 250-module baseline replay sample (1,081 ms) also differs substantially from the preliminary baseline median (235 ms). Use these as observations rather than guaranteed speedups.

Next qualification should repeat cold and warm loads on the target machine, measure physical interaction latency through paint and process-tree memory, check fully animated long runs and test branches and cross-links beyond these chain-like histories. Expanded geometry and interactions on the detailed path deserve separate measurement.

## M5 repeat on the same cloud toolchain

No video encoding or other heavy jobs were scheduled alongside these measurements. Initial generation overlapped clone setup and showed a 520 ms median at 25 files. The table uses a separate generation repeat after all browser and clone work finished. Shared VM load was uncontrolled. Python 3.12.14, Git 2.56.1 and offline headless Chromium 156.0.8078.79 at 1366×768. Two Git snapshots of numbered modules importing the preceding two where available, with only m000.py changing from empty to price=100. No business rows.

Three fresh Python processes per size timed invariant.main after import including output. Median milliseconds and maximum process RSS in KiB exclude child RSS. Repeated files had identical hashes. Three new pages per size in one browser loaded the report string via set_content through the next animation frame. Each page ran five actions of each kind. Interaction medians below pool 15 observations in milliseconds through the next animation frame, except replay which measures synchronous startup only. Search sets m000 through m004 directly. Selection inspects the first five indices. Inspector toggles the structural evidence disclosure. Heap is the maximum sampled JS allocation in bytes after forced collection. Neither frame timing nor heap measures physical display latency or whole-browser memory.

| Modules | Generate | Bytes | Init trials | Camera | Search | Select | Replay | Revision | Inspector | RSS KiB | Heap bytes |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 | 51.44 | 138826 | 570/892/1419 | 53 | 17 | 109 | 78 | 79 | 45 | 21216 | 1228036 |
| 100 | 78.35 | 204467 | 634/498/1170 | 49 | 17 | 43 | 5 | 47 | 45 | 21344 | 1290500 |
| 250 | 134.81 | 335819 | 916/552/681 | 50 | 17 | 27 | 18 | 52 | 47 | 21600 | 1548004 |
| 500 | 187.36 | 555069 | 853/988/2849 | 79 | 17 | 46 | 29 | 158 | 71 | 22112 | 1853940 |

Prior single loads of 6,099 and 4,595 ms at 250 and 500 modules fell to medians of 681 and 988 ms on unchanged code. Neither earlier value recurred. This supports variability as a possible explanation but cannot isolate the cause. The 500-module replay included a 629 ms stall. Compact rendering still uses 2,252 elements at 500 versus 9,735 before optimization. No repeatable initialization defect justified another renderer change. T14 remains open for the physical target, including its three-revision evidence workload, cold and warm opens, sustained interaction percentiles and process-tree memory.

## M5B frontend comparison

Repeated the M5 two-snapshot fixture and driver on the cloud VM before recording video. Each row shows M5 → M5B medians in milliseconds. Three fresh analyzer processes and three fresh offline Chromium pages at 1366×768 per size. Each page contributed five observations per action. Replay measures synchronous startup, other interactions run through the next frame. The disclosure is the structural inspector. Measurements preceded final keyboard handling and drawer fixes. No hardware inference is intended.

| Modules | Generate | Init | Camera | Search | Selection | Replay | Revision | Inspector |
|---|---|---|---|---|---|---|---|---|
| 25 | 51→57 | 892→556 | 53→60 | 17→19 | 109→98 | 78→36 | 79→73 | 45→45 |
| 100 | 78→64 | 634→666 | 49→25 | 17→17 | 43→36 | 5→5 | 47→57 | 45→38 |
| 250 | 135→110 | 681→626 | 50→41 | 17→17 | 27→42 | 18→10 | 52→69 | 47→55 |
| 500 | 187→192 | 988→871 | 79→85 | 17→17 | 46→43 | 29→15 | 158→141 | 71→57 |

All twelve 600 ms idle observation windows recorded zero world mutations and no pending scene frame. This is a limited idle check. At 500 modules, the report grew from 555,069 to 568,675 bytes. Maximum sampled post-GC JS heap was 1,903,984 bytes. The 250-module selection and revision medians rose, while replay startup fell. Shared VM timing variation and the small sample preclude attributing every difference to the implementation. Retain the compact SVG path. Dense exploded views are a separate workload.
