# Invariant • 0.4
Trace a failed business rule from recorded rows to a Python source change and its potential dependents. Offline, no API keys, no package installation.

## Try it
Open Invariant.html from the release ZIP in a browser with JavaScript enabled. Choose demo-broken. Tea replenishment expects three items and receives six. Inspect inputs for the full row set. Drag the 3D scene to rotate, play to orbit, scroll to zoom or switch to 2D. Select Changes to see the dropped group constraint. Switch to demo-fixed to check recovery. Export report downloads Markdown for the selected revision.

## Restore the project
From the extracted release folder, restore the Git history and the three annotated scenarios using the bundle. If you already cloned the repository with tags, skip the clone and cd commands.

    git clone Invariant.bundle invariant-dev
    cd invariant-dev
    python3 invariant.py --strict
    python3 -m unittest -v

Python 3.11+ and Git are required for history. The optional dashboard test uses Node 20+ after report generation. Run node test_ui.cjs. Push tags along with the branch when moving to a remote. The GitHub Actions workflow expects demo-base, demo-broken and demo-fixed.

## Try another project
Start with a small Python source directory containing checks.json. From the extracted release, the working tree mode also works without cloning.

    python3 invariant.py sample -o current.html
    python3 invariant.py /path/to/source --refs HEAD~1 HEAD working -o review.html --strict

List revisions oldest first. Each needs a capture at the same path. Output overwrites the chosen HTML file. Strict mode returns 1 on any failed check in the final revision, 0 otherwise. Invalid evidence or an unresolved revision returns 2. A first snapshot has no diff. Comparisons are between the supplied revisions, so skipped commits cannot be attributed.

## Capture contract
Use sample/checks.json as a template. Your own trusted test suite exports rows and checks from one observation window. Each check needs a name, a module path relative to the source directory and a rule. Record observed outputs separately from expected logic. The analyzer never imports your application. Only run your own trusted capture code.

- filter compares actual (a list of string IDs) against rows matching every key in where and optionally below (two numeric field names in strict less-than order). IDs must be unique. Order is ignored, duplicates matter.
- sum multiplies the numeric fields listed in fields per row and compares their sum with actual. Prefer integer minor units for money. No rounding policy is inferred.
- range counts values outside inclusive min and/or max for field.
- unique counts distinct repeated values of field.

Range and unique expect zero violations. The demo uses a synthetic roastery fixture. Run python3 sample/capture.py to inspect a fresh capture. A stale or invented capture can mislead, so regenerate it in CI and compare it to the saved JSON.

## Limits
The map follows static absolute imports within one Python root. Relative and dynamic imports, package versions and runtime calls are outside this version. Import diagnostics flag possible external packages for review. Impact is an estimate from both import graphs. The dashboard displays recorded inputs and source diffs, not runtime data lineage. Avoid sharing reports containing secrets or personal data. Review exported Markdown before publishing. Use small trusted local repositories and UTF-8 files. The demo's failure was deliberately introduced. No customer data is included.

## Replay the impact
In demo-broken, click Explode and then Replay impact. Pause or drag the timeline to follow filters.py through inventory.py, summary.py and capture.py. Highlighted arrows reverse during replay to follow callers. The static graph estimates potential impact. The recorded rule results show what actually failed. The floating crystal and layers are decorative. Select Assemble to close them or reset the camera with 0 while the map has focus.
