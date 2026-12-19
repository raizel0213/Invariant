# Strict verification in CI

Use a trusted installation outside the inspected root. Run the analyzer against a stable directory or immutable commits. Commit checks.json with the Python source for historical comparisons. Keep generated HTML outside the project.

    python3 invariant.py /projects/invoice --refs HEAD~1 HEAD --strict -o review.html

For a single working-tree gate omit --refs. With no positional directory, Invariant selects the three original legacy snapshots. The default view opens on the middle example, but the strict gate always evaluates the last selection and its outstanding requirements. Use the exact exit status. An existing HTML file cannot establish success.

| Condition | Ordinary | Strict |
|---|---:|---:|
| Invalid capture anywhere, invalid arguments, source parse error, Git read or output error | 2 | 2 |
| Final missing, stale or legacy evidence | 0 | 2 |
| Earlier verified rule ID absent from final matched capture | 0 | 2 |
| Final verified failure with all required IDs | 0 | 1 |
| Final verified pass with all required IDs | 0 | 0 |

Apply the table top to bottom. The required set is the union of IDs in all earlier verified snapshots, including failures. A gap cannot erase that set. An intermediate missing, legacy or stale capture is a labelled gap, and an earlier verified failure may be followed by a successful final gate. Changed inputs or definitions block a recovery claim but do not independently block a valid final evaluation. A missing ID blocks strict even when other rules fail. A single-ref gate cannot detect IDs removed from unselected history.

Invalid captures and source parse errors retain useful structural reports when possible. Operational failures can prevent generation altogether. Check diagnostics and archive the current job's output only. Review the report for sensitive content before sharing.

## Repository workflow

.github/workflows/check.yml uses a full checkout including the original tags, Python 3.11 and 3.12, and Node 22. Run the following locally from a trusted Invariant checkout.

    python3 -m unittest -v
    python3 invariant.py
    node test_ui.cjs
    python3 sample/capture.py | diff - sample/checks.json
    python3 demo_evidence.py
    node test_ui.cjs Invariant-Evidence-Intelligence.html

Use Bash with pipefail for the capture comparison. The workflow separately checks all three legacy tags for exit 2, the Legacy unverified label and a nonempty report. For example, the following command should return 2.

    python3 invariant.py sample --refs demo-fixed --strict -o legacy.html

demo_evidence.py is a trusted development fixture. It runs only the repository's own sample capture in disposable copies and constructs a new local Git history. It checks baseline 0, regression 1, stale 2, fresh recheck 1, recovery 0 and malformed JSON 2. It also checks exact IDs, totals, counts and adjacent transitions. The separate analyzer and general packaging utility never run application code. The synthetic report is written to Invariant-Evidence-Intelligence.html by default. Specify -o to redirect it.

Local exercise of these commands does not establish a successful hosted workflow run.
