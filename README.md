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

## Analyze a project without checks.json

Run from the Invariant directory with Python 3.11+. Point the CLI at a directory containing one or more Python files. No Git, capture, project dependencies or instrumentation are required for the working tree. Choose a report path outside the inspected project. Existing output is overwritten.

    python3 invariant.py /path/to/project -o review.html

For a four-module directory without a capture, expect exit 0 and the following output.

    working 4 modules, Structural Analysis — Missing: No checks.json at the source root.

Open review.html offline with JavaScript enabled. Structural Analysis shows module and local dependency counts. Select a node to see imports and direct dependents. Imports lists external candidates and warnings. Export report saves the current snapshot as Markdown. The first snapshot has no comparison, so replay is disabled. Data requires a usable capture. Missing evidence gives no business verdict.

## Compare revisions or add observations

    python3 invariant.py /path/to/project --refs HEAD~1 HEAD working -o history.html
    python3 invariant.py sample --strict -o current.html

For history, use a local Git repository and supply revisions oldest first. Adjacent snapshots are compared even if only some have checks.json. Skipped commits cannot be attributed. Place a trusted checks.json in the selected source directory for each snapshot where business checks are wanted. See the capture contract below. Rebuild after adding it.

| Condition | Normal exit | With --strict |
|---|---|---|
| Final capture missing | 0 | 2 |
| Final recorded checks pass | 0 | 0 |
| Final recorded checks fail | 0 | 1 |
| Any invalid capture or fatal source, revision or output error | 2 | 2 |

An invalid capture takes precedence. For missing or invalid evidence, a successful source scan still writes a structural report and explains the status. Correct malformed JSON or rule fields before relying on recorded checks. Fatal errors such as an empty source directory prevent a new report. Check the command result before opening an older file. Existing 0.4 captures keep their original evaluation policy. Source freshness is not verified.

## Capture contract
Use sample/checks.json as a template. Your own trusted test suite exports rows and checks from one observation window. Each check needs a name, a module path relative to the source directory and a rule. Record observed outputs separately from expected logic. The analyzer never imports your application. Only run your own trusted capture code.

- filter compares actual (a list of string IDs) against rows matching every key in where and optionally below (two numeric field names in strict less-than order). IDs must be unique. Order is ignored, duplicates matter.
- sum multiplies the numeric fields listed in fields per row and compares their sum with actual. Prefer integer minor units for money. No rounding policy is inferred.
- range counts values outside inclusive min and/or max for field.
- unique counts distinct repeated values of field.

Range and unique expect zero violations. The demo uses a synthetic roastery fixture. Run python3 sample/capture.py to inspect a fresh capture. A stale or invented capture can mislead, so regenerate it in CI and compare it to the saved JSON.

## Limits
The map follows static absolute imports within one Python root. Relative and dynamic imports, package versions and runtime calls are outside this version. Import diagnostics flag possible external packages for review. Impact is an estimate from both import graphs. Replay follows only the current graph and can omit deleted paths or removed dependencies. The dashboard displays recorded inputs and source diffs, not runtime data lineage. Avoid sharing reports containing secrets or personal data. Review exported Markdown before publishing. Use small trusted local repositories and UTF-8 files. The demo's failure was deliberately introduced. No customer data is included.

## Replay the impact
In demo-broken, click Explode and then Replay impact. Pause or drag the timeline to follow filters.py through inventory.py, summary.py and capture.py. Highlighted arrows reverse during replay to follow callers. The static graph estimates potential impact. The recorded rule results show what actually failed. The floating crystal and layers are decorative. Select Assemble to close them or reset the camera with 0 while the map has focus.
