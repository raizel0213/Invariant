# Frontend review at 7c6e977

| Requirement | Entry status | Evidence before implementation |
|---|---|---|
| Dashboard | Partially implemented | view.html.in render, rulePanel and bar |
| Labels | Partially implemented | draw only collision-checks packages or larger maps |
| Advanced 3D | Partially implemented | draw, arrange, prepare, explode, focusPath |
| Expanded investigation | Missing | graph has only inline controls |
| Camera | Partially implemented | centerSelection, keys and instantaneous resetView |
| Timeline | Already implemented and verified | choose, track, scrub and M5 browser tests |
| Evidence inspector | Already implemented and verified | evidencePanel and M5 state checks |
| Command palette | Missing | finder only searches modules |
| Guided investigation | Missing | help dialog is static |
| Micro-interactions | Partially implemented | animateScene plus continuous idle effects |
| Responsive design | Already implemented and verified | five M5 viewport checks |
| Landing page | Missing | no site sources |
| Pages distribution | Missing | M5 archive is for recovery |
| Visual review | Partially implemented | previous screenshots only |
| Video | Partially implemented | pre-M5 recording only |

## Local RC 2 implementation

The renderer in view.html.in keeps the original projection and snapshot layout. draw lifts the focus, shades by projected depth and places captions in a final collision-checked layer with selection priority. The simplified large-map path still updates retained elements. Elevation, shadows, crystal separation and color emphasis describe UI state. Only prepared imports, changes and snapshot traces establish analytical connections.

expandMap uses a CSS workspace on all browsers. It leaves browser chrome accessible, supports Escape, and saves camera, selected snapshot, timing, disclosure choices and search. The inspector becomes a drawer. Motion preference changes persist. Use the transport to scrub in this mode. Restore returns to the revision strip. glide eases a reset on small maps. Dense and reduced-motion resets are immediate. Manual input interrupts glide.

openCommands filters available actions and modules. The existing Ctrl K picker remains available. startTour, stepTour and endTour use the five-phase synthetic fixture. The user chooses whether to download at the last step. Standalone reports require no site or server. The optional build and validation scripts use installed Playwright and /usr/bin/chromium only during development.

### Local build from the project root

Use fresh paths outside the checkout. The generator writes the two reports, four browser screenshots, six static SVG projections, local fonts and license, a validation note and the three site files. Each hero angle is a separately rendered perspective. Pointer tilt only affects presentation. Launch Demo opens the full renderer.

    python3 demo_evidence.py -o ../demo.html
    python3 invariant.py . --refs 55e4419 244a3a6 6ccd70d 718231a e08a247 d8f8cf8 -o ../self.html
    python3 pages/build.py ../demo.html ../self.html ../site
    python3 pages/verify.py ../site ../screens

The verifier intercepts requests under a simulated /Invariant/ prefix, serves files from the local build and rejects unexpected requests. Production hosting, assistive technology, browser-native fullscreen and independent mobile hardware are outside this test. Representative contrast ratios from sRGB values are 7.28:1 for dashboard muted text on the panel, 8.86:1 for landing copy against the bright gradient endpoint, 12.99:1 for the launch button and 13.35:1 for the focus outline against the panel. This is a sample, not an accessibility certification.

## Review outcome

The new Pages interaction suite and previous map suite passed at 1920×1080, 1366×768, 1280×720, 768×1024 and 390×844. Each new run checked the seven default labels for intersection, document width, keyboard focus, two workspace round trips, module selection, palette dismissal and activation, guide navigation, recovery export and the six-snapshot report. The full-motion desktop control also paused replay and interrupted reset. The previous suite checked a retained historical deletion example and the new 250-module map. The recorded walkthrough runs 54.5 seconds. Its scenes are the live demo, including commands and the guided flow. The Pages landing experience is documented in separate screenshots.

The 52 Python tests, eight default Node groups, extra demo checks, legacy exits, sample comparison and strict fixture assertions passed. Synthetic commit hashes vary between generated demo runs. Original project tags remain unchanged. No hosted candidate run, live Pages test or target-device benchmark is implied. Keep final publication pending owner review and the open RC 1 qualification gates.
