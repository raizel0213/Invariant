# GitHub pull request impact reports

Use this template for public Python repositories on GitHub.com. Reviewers get a short job summary and one offline dashboard. The comparison uses the base and head commits from the event, so changes on the base since divergence also appear. This is a two-snapshot comparison. It does not compute a merge base or use the proposed merge commit.

## Install on the base branch

From a trusted Invariant checkout containing this milestone, copy the standard-library analyzer, HTML template, bundled fonts with license and workflow into a separate target checkout. Choose unused destinations. Review these files and land them on the target base branch through your normal review process before relying on reports. A PR that installs the analyzer for the first time cannot use it from the old base.

```bash
target=/path/to/your-python-project
mkdir -p "$target/.github/workflows"
mkdir "$target/.github/invariant"
cp pr_impact.py invariant.py impact.py evidence.py import_resolver.py view.html.in "$target/.github/invariant/"
cp -R fonts "$target/.github/invariant/"
cp examples/pr-impact.yml "$target/.github/workflows/pr-impact.yml"
```

The analyzer skips dot directories, including its own vendored copy. No Python packages, project installation, service credentials or paid APIs are needed. Update the trusted copy and pinned actions through reviewed changes.

## Copyable workflow

Save as `.github/workflows/pr-impact.yml` after installing the helper files above. The same YAML is in [examples/pr-impact.yml](../examples/pr-impact.yml).

```yaml
name: Invariant PR impact
on: pull_request
permissions:
  contents: read

jobs:
  impact:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - name: Get trusted analyzer from the base commit
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          ref: ${{ github.event.pull_request.base.sha }}
          path: base
          fetch-depth: 1
          persist-credentials: false
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
        with:
          python-version: '3.12'
      - name: Read PR objects without checking out the contributor's files
        id: objects
        env:
          PR_NUMBER: ${{ github.event.number }}
          HEAD_SHA: ${{ github.event.pull_request.head.sha }}
        run: |
          git -C base fetch --no-tags --no-recurse-submodules --depth=1 origin "refs/pull/$PR_NUMBER/head"
          test "$(git -C base rev-parse FETCH_HEAD)" = "$HEAD_SHA"
      - if: failure() && steps.objects.outcome != 'success'
        run: echo 'Invariant could not prepare the base and exact PR head. Check access and rerun the latest event.' >> "$GITHUB_STEP_SUMMARY"
      - name: Compare the event snapshots
        id: review
        env:
          BASE_SHA: ${{ github.event.pull_request.base.sha }}
          HEAD_SHA: ${{ github.event.pull_request.head.sha }}
        run: |
          python3 -I -S base/.github/invariant/pr_impact.py base "$BASE_SHA" "$HEAD_SHA" \
            -o "$RUNNER_TEMP/Invariant-PR.html" >> "$GITHUB_STEP_SUMMARY"
      - name: Keep the report even when analysis is partial
        if: "!cancelled() && (steps.review.outcome == 'success' || steps.review.outcome == 'failure')"
        uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2
        with:
          name: invariant-pr-${{ github.event.number }}-${{ github.run_attempt }}
          path: ${{ runner.temp }}/Invariant-PR.html
          if-no-files-found: error
          retention-days: 7
```

## Read the result

Open the workflow run's **Summary**. Under **Artifacts**, download `invariant-pr-<number>-<attempt>`, extract it and open `Invariant-PR.html` locally with JavaScript enabled. Retention is seven days subject to repository policy. No comment or write permission is needed.

In **Changes**, inspect the source diff. Choose **Previous** or **Current** and select a dependent to expand its shortest path and source lines. **Imports** shows unresolved and external candidates. **Evidence inspector** shows fingerprints and rule transitions. **Export report** downloads more detailed Markdown for the selected snapshot.

### Example from the local pricing fixture

The branch changed a fee, moved a module and left one old import behind. The summary excerpt below abbreviates the revision IDs.

Base `9b43548` → Head `eadc078`

- **Modified (1)** · `rates.py`
- **Added (1)** · `vat.py`
- **Deleted (1)** · `legacy.py`

Moves appear as separate deletions and additions.

### Potential dependents
Arrows follow reverse imports from a change. Reachability does not prove a failure.

**Base**
- Direct (2)
  - `legacy.py` → `audit.py`
  - `rates.py` → `invoice.py`
- Indirect (1)
  - `rates.py` → `invoice.py` → `checkout.py`

**Head**
- Direct (1)
  - `rates.py` → `invoice.py`
- Indirect (1)
  - `rates.py` → `invoice.py` → `checkout.py`

External candidates outside the local graph · base 0, head 1. Check **Imports** for unresolved dependencies.

### Business evidence

- Base · **Missing** · ⚠ No verified verdict. Review the evidence inspector for details.
- Head · **Missing** · ⚠ No verified verdict. Review the evidence inspector for details.

The old graph explains why `audit.py` merits review. Its import of `legacy` is now an external candidate. Invariant cannot tell whether that name will resolve at runtime.

## Interpretation and limits

- A module is an included regular Python file. Changes compare decoded text by path. A rename appears as deletion and addition. File modes, non-Python files, symlinks and excluded directories do not add graph nodes.
- Each snapshot traces outward from all changes present there. Changed files are seeds, excluded from dependent counts. Direct means nearest distance one, indirect means two or more. A dependent can appear on both sides. Equal traversals share a section. Paths never cross snapshots.
- The summary lists up to six names per change group, four shortest-path examples per dependent group and three warnings. Long paths and names are shortened. Open the artifact for full names, warnings and import records. See [resolution limits](../README.md#limits) for dynamic imports, one-root detection and package assumptions.
- A verified result compares supplied rows against declared rules with matching source bytes. A contributor can supply both data and rules. Invariant cannot authenticate the producer, prove a runtime failure, or establish causality. Missing, stale, legacy and invalid evidence provide no verified verdict. A change to checks.json alone can alter verdicts with zero Python changes.
- The workflow fetches the public base repository's pull ref without retained credentials, including for forks. It checks the fetched head against the event SHA, never checks out the head, runs only base tooling with isolated Python and has a ten-minute job timeout. Fork runs may require GitHub approval. Review changes to workflow YAML itself before approving a run. Use GitHub-hosted runners. The read-only permissions and isolation apply to this template. Invariant's own test workflow is separate and runs development tests.
- This anonymous fetch assumes public access. A moved or missing pull ref, inaccessible base, or checkout failure stops comparison. Rerun the latest event after checking access. Do not switch to a privileged trigger to work around fork restrictions.
- Reports contain source diffs, Git metadata, import statements and potentially all captured rows. Use only data appropriate for everyone with artifact access. Keep sensitive values out of the repository. Treat downloaded reports as untrusted content and review them offline. Large or pathological inputs can exceed runner limits.

## Reproduce locally

Use a trusted Invariant checkout and local Git objects for both commits. Supply exact hashes for reproducible results. The helper also accepts Git revision names. A branch called `working` resolves as a Git revision.

```bash
python3 -I -S pr_impact.py /path/to/project main feature/fees -o impact.html > impact.md
```

| Exit | Meaning |
|---|---|
| 0 | Report generated, including no Python changes or no Python files. Review warnings and evidence independently. A verified mismatch is advisory. |
| 2 | Invalid evidence or a source parse error on either side. A partial HTML report and summary are retained when possible. Usage, missing revision and operational errors also return 2 and may prevent generation. |

The workflow runs artifact upload after analyzer failure where possible. A missing output is an error. The upload step does not turn a failed analysis green. Fetch, setup or runner failures have their own nonzero statuses. For business-rule enforcement, retain a separate [strict verification job](CI.md) with trusted observations. The original local CLI and strict exit policy are unchanged.
