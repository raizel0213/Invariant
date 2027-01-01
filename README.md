# Invariant • v1.0.0-rc.2 (local candidate)
Trace a failed business rule from recorded rows to a Python source change and its potential dependents. Offline, no API keys, no package installation.

## Pull request impact reports

Compare two fetched Git revisions from a trusted Invariant checkout with Python 3.11+ and Git. Replace the example path and refs with the target repository and the two exact commit IDs. Keep both outputs outside the target.

```bash
python3 -I -S pr_impact.py /path/to/project main feature/fees -o impact.html > impact.md
```

For a public GitHub project, follow the [Actions quickstart](docs/PR-IMPACT.md) to install the analyzer on the base branch and copy the [workflow template](examples/pr-impact.yml). Open **Actions → Invariant PR impact → Summary**, then download the HTML artifact to inspect paths and evidence offline. The report job makes no PR comments. A successful job can still report a business-rule failure or missing observations.

## Try it
Open Invariant-M5B-Demo.html from the candidate ZIP for the [verified walkthrough](#evidence-inspector-and-verified-demo). Open Invariant-Self-Analysis.html to compare six stages of this project. For the original legacy scenario, run python3 invariant.py in a full clone and open Invariant.html in a browser with JavaScript enabled. Choose demo-broken. Tea replenishment expects three items and receives six. Inspect inputs for the full row set. Drag the 3D scene to rotate, play to orbit, scroll to zoom or switch to 2D. Select Changes to see the dropped group constraint. Switch to demo-fixed to compare the recorded results. These original tags are Legacy unverified. Export report downloads Markdown for the selected revision.

## Investigate in the offline dashboard

Choose Walkthrough in the synthetic demo for an optional eight-step investigation. Use Next or Previous, skip to export, or leave with Escape. No file downloads until you request one. Expand gives the map the workspace and keeps the inspector available as a drawer. Restore or Escape returns to your earlier camera and selection.

Press Ctrl K to find a module or Ctrl Shift P to search commands and modules. Use Up, Down and Enter in either picker. Choose Auto, Full, Reduced or Off for motion. Read the [frontend notes](docs/M5B.md) for the optional static site build. The Pages ZIP contains its own index.html and local reports. The offline dashboard has no site dependency.

## Start from GitHub

    git clone https://github.com/raizel0213/Invariant.git
    cd Invariant
    python3 demo_evidence.py -o Invariant-Demo.html

Open the generated file directly. The public branch may predate local qualification. Python 3.11+ with the standard library and Git are sufficient for the demo. Allow writable temporary storage for its disposable history. Keep fonts and view.html.in alongside the scripts. A source ZIP supports working scans and the synthetic demo with Git installed. Without .git it lacks the original scenarios and revision history required for the default report and full test workflow. Use a full clone or the bundle below.

[Release checks](docs/RELEASE-QUALIFICATION.md) · [Independent projects](docs/REAL-WORLD-VALIDATION.md) · [Changes](CHANGELOG.md)

## Restore the project
From the extracted release folder, restore the Git history and the three demonstration tags using the bundle. If you already cloned the repository with tags, skip the clone and cd commands.

    git clone Invariant-M5B-Source.bundle invariant-dev
    cd invariant-dev
    python3 invariant.py
    python3 demo_evidence.py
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
    python3 invariant.py /path/to/project --strict -o current.html

For history, use a local Git repository and supply revisions oldest first. Adjacent snapshots are compared even if only some have checks.json. Skipped commits cannot be attributed. Place a trusted checks.json in the selected source directory for each snapshot where business checks are wanted. See the capture contract below. Rebuild after adding it.

| Condition | Normal exit | With --strict |
|---|---|---|
| Verified pass at final snapshot | 0 | 0 |
| Verified failure at final snapshot | 0 | 1 |
| Final Missing, Stale or Legacy unverified | 0 | 2 |
| Final missing an earlier matched ID | 0 | 2 |
| Invalid evidence anywhere or operational error | 2 | 2 |

Exit 2 overrides 1. Strict verification uses the last supplied snapshot. Earlier failures can be followed by a successful gate. See [CI usage](docs/CI.md). Keep output outside the inspected project. Review diagnostics even when a report was written.

## Evidence inspector and verified demo

Run **python3 demo_evidence.py** from Invariant. Open Invariant-Evidence-Intelligence.html. This builds five local synthetic revisions in a disposable directory using fresh observations from the trusted Roastery fixture. No inspected project is executed. The original tags remain unversioned and now return strict code 2.

Start with baseline. Choose regression to see the three unexpected IDs. Expand Compare observations for the prior value. Select stale and expand Evidence inspector for the captured and analyzed digests and changed paths. Recheck confirms the failure with fresh data. Recovery restores the category condition. The recheck makes the recovery comparison adjacent. The report does not infer a transition across the stale gap.

## Capture contract

Export fresh rows and checks with stable IDs from a trusted producer. Use a fixed source snapshot through collection and packaging. Archive any existing checks.json first. The helper creates a new file and refuses replacement.

    python3 capture_evidence.py /path/to/project /path/to/fresh.json --producer "Inventory test export" --capture-id batch-42
    python3 invariant.py /path/to/project --strict -o review.html

See the [v1 contract and complete example](docs/EVIDENCE.md) for inputs and the trust boundary. Matching source bytes cannot establish the truth of external observations. Never stamp old data as fresh. A check module is a declared association.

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
The resolver models one conventional import root. It does not execute packages, emulate runtime path changes, follow re-exports, expand namespace packages or resolve installed versions. Dynamic detection is heuristic. Implicit ancestor initialization is outside the graph. A source error leaves the file visible with no inferred outgoing edges. Impact is an estimate from both import graphs. Replay uses separate historical and current routes. A missing import or parse error can limit the paths available. The dashboard displays recorded inputs and source diffs, not runtime data lineage. Avoid sharing reports containing secrets or personal data. Review exported Markdown before publishing. Use small local repositories. Python source encoding declarations are honored. Captures and Git paths must be UTF-8. The demo's failure was deliberately introduced. No customer data is included.

## Replay the impact

In demo-broken, select Explode and then Replay impact. Scrub from filters.py to inventory.py, summary.py and capture.py. Ordinary arrows point from importer to dependency. Replay particles travel in reverse, toward possible dependents. The layers and crystal are decorative. Drag to rotate, use arrow keys, zoom with + and − and press 0 for reset. A direct dependent is one hop from a change. Indirect dependents are at least two hops away.

The first supplied snapshot establishes a baseline. Later snapshots compare adjacent selections in the supplied order. An added or deleted path is a change even when the file is empty. Moving a file counts as deletion and addition. The history cards show add, delete and modify counts. A map with no reachable changes has no replay.

- **Previous** shows the earlier graph and changes present there. **Current** shows the selected graph and changes present there. These controls filter the map. Rule evidence, Imports and the structural statistics remain tied to the selected revision.
- **Comparison** includes selectable deleted modules and dashed previous-only edges. A plus marks new edges. The shown count includes historical nodes. The affected count includes each changed or reachable path once. Separate replay phases preserve actual snapshot relationships. Matching traversals share one phase.
- Select an affected module to see its changed origin, hop count and a shortest route for each applicable snapshot. Expand a hop for its import site. **Focus path** dims unrelated nodes. **Restore full graph** or reset returns to normal. Previous-only modules are absent from the current source.
- Expand partial-map warnings before interpreting changes. Source failures and unresolved imports can remove edges from the known graph. A change in the automatically selected import root is flagged. Use --source-root for a fixed base present in all snapshots.
- Auto motion follows the system preference. Full motion enables playback. Motion off shows the result immediately. Use the timeline to inspect individual stages, including in reduced motion. Above 60 modules, simpler symbols and stage updates reduce redraw cost. The complete dependency records remain available.
- Export report covers the selected revision and its comparison, independent of the map filter. Markdown includes both revision identities, changed paths, edge differences, replay hops, supporting sites and warnings. Review sensitive source statements before sharing.

### ParcelDesk History

This is a synthetic six-commit example, separate from the original demonstration. With the supplied fixture checkout, generate the standalone report outside the project using the following command.

    python3 invariant.py "/path/to/ParcelDesk History" --refs baseline pricing shipping rollback deletion recovery -o Invariant-ParcelDesk-History.html

Select deletion, then checkout.py. The previous path starts at shipping/legacy.py, continues through orders/service.py and ends at checkout.py. Switching to Current removes the deleted node. The unresolved import is visible in the warning. Recovery reconnects shipping rates. These are static source changes with no business capture or verified runtime outcome.

See [the historical contract](docs/HISTORY.md) for the algorithm and [the evidence ledger](docs/CODEX-EVIDENCE.md) for measured limitations.

## Find a module and follow its connections

On Impact map, press **Ctrl K** (Command K on macOS) or use **Find module**. Type a filename, project-relative path or dotted package name. Use ↑ and ↓ to cycle through matches, Enter to inspect and Escape to clear. The results follow the selected map view. Switch to Comparison or Previous to find a deleted module. Hover over a node or focus it by keyboard to preview its full path and the number of visible incident connections. That count includes historical edges in Comparison. It is independent of the affected count.

Maps with more than twelve identities across the selected history wrap into rows. Every position is a display choice. Follow arrows and inspect the labelled hops for dependency direction. Above 60 identities, the map uses compact markers and displays full names on demand. Select Explode for detailed geometry. Reset camera (0 on the graph) restores the default fit. Choosing a revision keeps the current orientation. The Reduced and Off settings both make replay and assembly immediate. Auto follows the system preference.

For the verified synthetic walkthrough, run the following command in the trusted checkout.

    python3 demo_evidence.py -o Invariant-Refined.html

Select regression, find summary.py and expand a previous or current hop. Choose Focus path and then Restore full graph. In stale, open Evidence inspector to see the source mismatch. Recheck and recovery establish the comparable pair. See [performance measurements](docs/PERFORMANCE.md) for the scope of browser testing.
