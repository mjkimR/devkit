---
reconcile_id: REC-contract-evidence-docs
status: resolved
targets: []
formal_docs:
  design: "none: the change adds contract markers to existing tests only; no source, mechanism or design anchor changes, and the DESIGN documents cover delivery and distribution"
  domain: "none: no domain entity, term or lifecycle changes; the markers name existing capability rules"
  operations: "none: no operations document routes pytest runs or evidence reports, and no command or workflow changes"
---

# Reconciliation: `SPEC-contract-evidence-docs`

## Living Spec Impact

No Living Spec document changes. The diff `5885d790b..HEAD` adds only `@pytest.mark.contract(...)` decorators and
two `import pytest` lines to existing tests in `packages/devkit-docs/tests/`, nine docs bundle rule test folders
and `packages/devkit-viewer/tests/`, plus the `devkit sync` hash update in `.devkit/installation.json`. No source,
command, output, capability rule text or architecture statement changes. CAP-DOCS-contract-evidence already owns
the marker form and the report; the markers are data that `devkit docs evidence` reads at collection, so the
related capabilities keep their current text. No capability `Check:` line needs a change: the markers link tests
to rules without a document edit, and the rules' existing check citations stay accurate.

## Contract comparison

- AC-01: `uv run pytest --collect-only -q` collects 7670 items with no error; every marker resolved through the
  plugin, which fails collection on an unresolved ID.
- AC-02: the diff has no removed line; every added line is part of a contract decorator, an `import pytest`, or
  the formatter's blank line after one import (review-01 AST strip-and-compare). `just test-affected --base
  5885d790b` passed 2945 tests.
- AC-03: review-01 sampled 41 pairs across all eight tagged capabilities; the one non-verifying pair
  (`CAP-DOCS-document-model#terminal-statuses` on a decision supersession rule test) was removed at bce6f5fc5 and
  the sample in that capability widened to 18 pairs (reverify-01).
- AC-04: the before and after evidence counts and the unverified primary rules are in the final change report.

## Deferred work and source feedback

None. Rules left unverified are reported data, not deferred work: writing new tests is a Non-Goal of this spec.
No source feedback was carried from Planning.
