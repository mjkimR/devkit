# spec-specify reference: bugfix characterization and evidence

Take the expected behavior from the explicit task instruction, and characterize the defect under the shared contracts
of `SKILL.md` §4. For the Red/Green and alternative-evidence rules, read the `Evidence contract` section of the
workflow file at the `path` that `devkit workflow show sdd-spec-bugfix --format json` reports.

## Stage `characterize`

Fill the skeleton's `Defect Characterization` items; write no user story.

- **Current behavior**: trigger, environment and observed wrong result, with evidence (log, failing command, test).
- **Expected behavior and its basis**: the result the contract requires, citing its capability, invariant document, use
  case, ADR or test by ID. If it cannot be kept (disputed, or a design decision rather than a defect), raise a problem for the Host.
- **Behavior to preserve**: neighboring paths and contracts that must keep working, their existing tests and the gap.
- **Reproduction conditions**: the exact command, data and environment, or the observation conditions when automation
  is impossible.
- **Acceptance criteria**: one `[AC-NN]` scenario for the resolved behavior and one per preserved behavior.
- **Screens**: when the fix changes a screen, draft it per `SKILL.md` §4.

## Stage `reproduce`

Write a test that fails on the characterized defect before any fix, keep it as the regression test and commit it
before the fix. Then:

```bash
devkit workflow envelope new --unit <dir> --kind red --stage reproduce \
  --summary "<defect reproduced as characterized>" \
  --check reproduced="PASS <test or command> fails as characterized" \
  --base <ref> --head $(git rev-parse HEAD)
```

- If the failure is not the characterized one, record `--check reproduced="FAIL ..."` and run
  `devkit workflow return --unit <dir> --to characterize`.
- If the commit of the reproduction test is refused (a sandbox or a denied commit), omit `--head` and state the
  refusal with `--assume`.

## Stage `fix-verify`

Before editing, confirm the cause by **Cause before fix** in the `Evidence contract` section of the workflow file (`path`
in `devkit workflow show sdd-spec-bugfix --format json`).

If the failing state should never exist and its confirmed origin lies outside the task's `_Boundary:`, never guard
against the symptom inside it:

- If an adjacent file is enough and the characterized scope and the contract stay unchanged, add that file to
  `_Boundary:` with `(scope extension: <reason>)` and fix the origin. `Write boundaries` in
  `.devkit/managed/development/subagents/development-worker.md` defines adjacent and denied files.
- If the characterized scope changes, run `devkit workflow return --unit <dir> --to characterize`.
- If the fix needs a contract change or a file that is denied or not adjacent, raise a problem for the Host.

If the same fault elsewhere lies outside the task's scope, report it; do not extend `_Boundary:` for it.

Fix within the task's `_Boundary:`, then verify resolution under the same conditions and preservation over the declared
paths:

```bash
devkit workflow envelope new --unit <dir> --kind green --stage fix-verify \
  --summary "<resolved and preserved>" \
  --check resolved="PASS <same conditions now give the expected result>" \
  --check preserved="PASS <preserved behaviors and the tests run>" \
  --base <ref> --head $(git rev-parse HEAD)
```

- If the cause is unconfirmed or there is no automated evidence, state the remaining uncertainty with `--unverified "<what remains unconfirmed>"`.
- If the fix needs a contract change or a design choice outside the agreed intent, raise a problem for the Host and
  state whether the reproduction evidence still holds.
