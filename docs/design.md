# Why Invariant
A stock filter once expanded ten matches to hundreds of rows. Rechecking the numbers, reproducing the failure and separating it from changing inventory took far longer than spotting the symptom.

A maintainer reviewing a Python change needs to see which rule failed, what evidence supports it, which modules import the changed file and whether the next capture resolves it. Use small JSON snapshots tied to Git revisions. Analyze them offline without importing application code. Track the precise row IDs so equal counts cannot hide a wrong result. Scope the first release to a Python source root with absolute local imports. A changed file is a clue, not proof of causation.

Acceptance test
- Compare a working stock filter with one that drops a category. Show the extra IDs and upstream modules.
- Show a passing fix against the same fixture.
- Run without accounts, a server, third-party packages or an API key.
