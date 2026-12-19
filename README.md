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

## Inspect a Python package

Run Invariant from its own directory. Use the project directory as the stable basis for file names, Git history and checks.json. An import root controls dotted names without changing those paths.

    python3 invariant.py /projects/ParcelDesk -o parcels.html
    python3 invariant.py /projects/ParcelDesk --source-root src -o explicit.html
    python3 invariant.py /projects/flat --source-root . --refs HEAD working -o changes.html

By default each snapshot uses src/ if it contains Python source and lacks its own __init__.py, otherwise the project directory. A package directory needs __init__.py at each level. Use an explicit relative root to resolve overlapping layouts or keep the same choice across revisions. The option selects where imports resolve. Files outside that root still appear as inspected nodes. Use a narrower project directory to limit the scan.

For example, ParcelDesk has src/parcel/__init__.py, orders/ and shipping/ packages with their own initializers, and a model.py in each. In src/parcel/orders/service.py, the following imports resolve to orders/model.py and shipping/quote.py within parcel.

    from . import model
    from ..shipping.quote import estimate

Select service.py and expand Import details for the source line, statement, target and category. Imports lists the selected root and records for every module. A shortened label retains the full path in the hover title and inspector. Markdown includes import records. Review statements and diffs before sharing.

| Category | Interpretation |
|---|---|
| absolute local, relative local | Indexed module or explicit package initializer. Aliases retain the original name. |
| stdlib | Top-level name recognized by the analyzer's Python standard-library list. |
| external candidate | Unknown absolute root. Installation status is unknown. |
| unresolved local, unresolved relative | No indexed local target or invalid package ascent. Check the selected root and package boundaries. |
| ambiguous | Competing root names or a module/package collision. No target selected. |
| unsupported namespace | Source directory without a conventional top-level package boundary. |
| star | Base dependency retained when resolvable. Exported names are not expanded. |
| dynamic | Recognized __import__ or importlib.import_module call. No guessed target. |
| parse error | Invalid syntax or source encoding. A partial report preserves other modules and the CLI exits 2. |

Imports inside functions, conditions and TYPE_CHECKING blocks are potential dependencies. An explicit package base and a matching child module can both be dependencies. Imported symbols do not cause a search for similarly named files. See [resolver design](docs/design.md) and [M2 measurements](docs/CODEX-EVIDENCE.md).

## Limits
The resolver models one conventional import root. It does not execute packages, emulate runtime path changes, follow re-exports, expand namespace packages or resolve installed versions. Dynamic detection is heuristic. Implicit ancestor initialization is outside the graph. A source error leaves the file visible with no inferred outgoing edges. Impact is an estimate from both import graphs. Replay follows only the current graph and can omit deleted paths or removed dependencies. The dashboard displays recorded inputs and source diffs, not runtime data lineage. Avoid sharing reports containing secrets or personal data. Review exported Markdown before publishing. Use small local repositories. Python source encoding declarations are honored. Captures and Git paths must be UTF-8. The demo's failure was deliberately introduced. No customer data is included.

## Replay the impact
In demo-broken, click Explode and then Replay impact. Pause or drag the timeline to follow filters.py through inventory.py, summary.py and capture.py. Highlighted arrows reverse during replay to follow callers. The static graph estimates potential impact. The recorded rule results show what actually failed. The floating crystal and layers are decorative. Select Assemble to close them or reset the camera with 0 while the map has focus.
