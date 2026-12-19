# Evidence contract v1

Verification concerns supplied observations. A trusted producer must collect the data against the exact source tree being described. SHA-256 detects byte differences under this convention. Anyone able to replace observations can also replace their fingerprint. No signature, timestamp authority, age limit, external data check, execution trace or causal inference is provided. Keep the source stable through collection and analysis. Input and report files may contain sensitive data.

## Create a capture

From the trusted Invariant directory, point the helper at a separate project. For this synthetic example the only source is billing.py containing exactly the UTF-8 bytes of the following line with a single LF terminator.

    price = 3

Export the following **fresh.json** from your own observation process. The helper requires only rows and checks and will never execute the producer.

```json
{"rows": [{"id": "A", "units": 2, "price": 3}], "checks": [{"id": "amount", "name": "Invoice total", "module": "billing.py", "rule": "sum", "fields": ["units", "price"], "actual": 6}]}
```

    python3 capture_evidence.py /projects/invoice fresh.json --capture-id invoice-1 --producer "Synthetic invoice example"
    python3 invariant.py /projects/invoice --strict -o invoice.html

Use --captured-at with the actual UTC timestamp if packaging does not immediately follow collection. Otherwise the packaging time is used. Supply the same --source-root to both commands when overriding import resolution. The helper requires a filesystem supporting hard links, validates first and links a temporary file into place without replacing an existing checks.json. Archive any old capture separately. Never reuse old observations after a source change. Helper success means a valid file was written. Run the analyzer to gate outcomes.

The following complete checks.json was validated with the example source.

```json
{
  "rows": [
    {
      "id": "A",
      "units": 2,
      "price": 3
    }
  ],
  "checks": [
    {
      "id": "amount",
      "name": "Invoice total",
      "module": "billing.py",
      "rule": "sum",
      "fields": [
        "units",
        "price"
      ],
      "actual": 6
    }
  ],
  "schema_version": 1,
  "captured_at": "2026-12-19T10:11:50Z",
  "producer": "Synthetic invoice example",
  "capture_id": "invoice-1",
  "source_root": ".",
  "fingerprint": {
    "algorithm": "sha256",
    "digest": "65327a81864a2f30745dde0820bb0c9a176a68083179ab29171816328bc76570",
    "files": {
      "billing.py": "af099022d05553e4bdebef8632ddee7126b1f39b3e59bcc2473155d2e3ce124c"
    }
  }
}
```

## Validation

The UTF-8 JSON object requires all fields shown above. An optional revision string is informational. No other top-level fields are accepted. Use integer schema_version 1, a producer naming the capture method, a capture_id identifying the observation, UTC time in YYYY-MM-DDTHH:MM:SSZ form, and the canonical relative import root. Use printable nonblank strings for names, identifiers and paths. Both lists must be nonempty. Duplicate JSON keys, duplicate rule IDs or duplicate row IDs invalidate the entire snapshot. Invalid snapshots have no verified evaluations, even if other rules look valid. A missing actual field in a required rule is invalid. Absence of the entire file is Missing.

Each row has a stable string id. Additional columns are string, boolean or finite numeric scalars. V1 numbers must survive a JSON float round trip without decimal value loss, have absolute value at most 9007199254740991 and at most 12 fractional places in their parsed decimal representation. Boolean values cannot stand in for numbers. Prefer integer minor units. Decimal product and sum arithmetic traps inexact results.

Every check has id, name, module and rule. The module is a project-relative path present in the recorded source manifest. Extra rule keys are rejected. All referenced fields must exist in every row.

| Rule | Additional keys | Semantics |
|---|---|---|
| filter | where object, optional below pair of numeric column names, actual list of string IDs | Match equality predicates and strict first < second. Compare ID multiplicity. Empty output is valid. |
| sum | fields list of 1–32 numeric columns, numeric actual | Sum row products, with no tolerance. |
| unique | field | Count distinct repeated values. Inspect violating row IDs. Use an independent business key. |
| range | field and at least one of min, max | Count rows outside inclusive numeric bounds. |

Invalid example mutations of the complete capture include `"schema_version": 2`, `"actual": "6"`, `"fields": []`, repeating the same check or deleting actual. Changing actual from 6 to 7 produces a verified failure on matched source. Adding an empty file tax.py without recapture produces Stale.

## Source identity

The manifest includes all regular Python files under the supplied project directory, even outside the chosen import root. Paths are project-relative and slash separated. Exclude symlinks, components starting with a dot, venv, node_modules and __pycache__. Only names ending in .py are selected. Captures, HTML, non-Python configuration, data files and Git metadata are excluded. The import root is compared separately.

For each path in sorted order append the unsigned 64-bit big-endian length of its UTF-8 bytes, the path bytes, the same length encoding for its contents and the original content bytes. Hash this stream with SHA-256. Hash each file's bytes separately for the files map. Use lowercase hexadecimal. Working files and Git blobs use identical framing before Python decoding. Empty files, import-root changes and line endings matter. A digest mismatch with an identical manifest or the inverse is inconsistent and invalid. A changed manifest and digest yield stale evidence with added, modified and removed paths. A stale source may no longer contain a previously recorded module.

## Outcomes and transitions

The order is absent file, invalid capture, readable legacy data, stale v1, matched v1 with any failure, matched v1 with all rules passing. The original unversioned rows/checks shape without stable rule IDs retains recorded comparisons. Stale and legacy results retain their recorded arithmetic under an unverified label. No verified rate is shown for these states. Missing and Invalid have no rule results. See [CI policy](CI.md).

Compare adjacent supplied snapshots only. Key checks by id. Canonical JSON sorts object keys, and rows are indexed by id so row order is irrelevant. All input columns participate. Definitions omit display name, id and actual but retain module and all rule parameters. List order and numeric representation can conservatively prevent comparison. Changed definitions and inputs are labelled independently. Introduced and removed rules are reported when both snapshots are matched. Equal definitions and inputs permit Regression, Recovered, Continuing pass or Continuing failure. Missing, stale or incompatible evidence interrupts transitions. A later pass can satisfy CI without proving a recovery.

The report stores each transition once by ID. Earlier observations remain in the preceding run. Inspect the Data tab for a rule definition and the original values. Compare observations shows prior expected and actual values and notes. The Changes tab and map use the separate [historical contract](HISTORY.md). Recorded discrepancies and potentially affected modules are separate findings.
