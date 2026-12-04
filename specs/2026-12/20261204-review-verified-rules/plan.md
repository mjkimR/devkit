---
id: PLAN-review-verified-rules
spec: SPEC-review-verified-rules
---

# Technical Plan: `SPEC-review-verified-rules` Review-verified rule status

## 1. Constitution & Invariant Review

- `ADR-review-rule-status` (accepted, handoff) supersedes in part `ADR-computed-rule-status` and `ADR-rule-markers`;
  the design follows it. No further ADR is needed.
- `ARCH-08-1-agent-output`: `RULE_REVIEW_TESTED` is a `NOTICE`, so it never changes the exit, `--strict` included;
  `--status` errors are `ARGUMENT_INVALID` (exit `2`).
- `ARCH-05-2-components`: changes stay inside `devkit_docs.features.documents`, `devkit_docs.features.evidence` and
  `devkit_spec.features.governance`; `devkit_spec` already imports `devkit_docs.features.documents`. No new feature
  edge.
- `CAP-DOCS-document-model` section 3.4 rule 3: the parse memo fingerprint covers the parser source, so no memo version
  change.

## 2. Architecture Overview & Impact

- Target Docs Blueprint: `PROP-review-verified-rules-target` (Living Spec targets for this plan and reconcile.md).
- `devkit_docs.features.documents.models.rules`: `REVIEW = "review"`; `_MARKER` reads `planned|partial|review`;
  `review` is handled like `partial` (bare valid, argument or missing `]` malformed). Exported from
  `devkit_docs.features.documents`. `Rule.marker` docstring names `review`.
- `devkit_docs.features.evidence.services.status`: `REVIEW` appended to `STATUSES` (summary order `implemented`,
  `unverified`, `planned`, `partial`, `review`); `rule_status` returns `review` after `implemented`; new
  `review_tested(rule_id, rule, tests, path) -> RuleReviewTestedNotice | None` builds the notice.
- `devkit_docs.features.evidence.models.errors`: `RuleReviewTestedNotice` (`RULE_REVIEW_TESTED`, `NOTICE`).
- `devkit_docs.features.evidence.usecases.report`: `execute(..., statuses: Sequence[str] = ())` validates the values
  against `STATUSES` before loading the index (`ArgumentError`), filters after `--area` and `--uncovered`, before
  paging, and appends one `RULE_REVIEW_TESTED` per kept rule. `RuleEvidence` carries the document path for the target.
- `devkit_docs.features.evidence.cli.commands`: repeatable `--status STATUS`; passed through; repeated in
  `[NEXT_CMD: ...]`.
- `devkit_docs.features.evidence.usecases.show`: one `RULE_REVIEW_TESTED` per shown rule computed `implemented` with
  marker `review`.
- `devkit_spec.features.governance.usecases.hygiene.planned_rules`: `SPEC_REVIEW_MALFORMED` for a malformed `review`
  marker; `devkit_spec.base.errors.ReviewMalformedNotice`.
- Guidance: `capability-writing.md`, `templates/capability.md` (devkit-docs bundle), `spec-sync/SKILL.md`,
  `subagents/reconcile-reviewer.md` (spec bundle), `playbooks/drift-reconciliation.md` (catalog maintenance bundle);
  then `devkit sync` refreshes `.devkit/managed/` and `.devkit/installation.json`.
- `packages/devkit-docs/README.md`: the status module names `review`.
- Backfill: markers in `docs/capabilities/**` and the judgment table
  `specs/2026-12/20261204-review-verified-rules/materials/backfill-judgment.md`.

## 3. Component & Interface Design

```python
# devkit_docs.features.documents.models.rules
REVIEW = "review"
_MARKER = re.compile(r"(?::)?[ \t]+\[(planned|partial|review)(?=[\]: \t])")

# devkit_docs.features.evidence.services.status
STATUSES = (IMPLEMENTED, UNVERIFIED, PLANNED, PARTIAL, REVIEW)
def rule_status(rule: Rule, tests: Sequence[EvidenceTest] | None) -> str | None: ...
def review_tested(rule_id: str, rule: Rule, tests: Sequence[EvidenceTest] | None, path: str) -> AdvisoryError | None

# devkit_docs.features.evidence.usecases.report
EvidenceReportUseCase.execute(root, ids, area, uncovered, offset, limit, statuses=())
```

CLI: `devkit docs evidence [ID]... [-a TEXT] [--uncovered] [--status STATUS]... [-n N] [--offset N] ...`.
Text: `marker=planned|partial|review|-`, `[EVIDENCE_SUMMARY: ... planned=<n> partial=<n> review=<n> collected=...]`.
JSON: `summary.statuses` gains `review`.

Owners (fact-type table of `living-spec-writing`): the marker keyword and record value belong to
`CAP-DOCS-document-model`; the status order, notice code, summary key and `--status` flag to
`CAP-DOCS-contract-evidence`; the hygiene code to `CAP-GOV-spec-rules`; the reconcile check to
`CAP-DLV-delivery-workflows`.

Design, domain and operations impact: unaffected. The change adds a marker keyword, a computed status value and
a hygiene notice inside existing capability contracts; it introduces no design document responsibility, no domain
entity or invariant outside `CAP-DOCS-document-model` and `CAP-DOCS-contract-evidence`, and no operational procedure
(no persisted format: the parse memo fingerprint changes with the parser source; no deployment step).

## 4. Error Handling & Edge Cases

- `--status` with an unknown value: `ArgumentError` naming the value and the valid statuses, raised before the index
  loads and before any collection.
- `--status` repeated with the same value: deduplicated by membership test.
- A malformed `review` marker (`[review: x]`) counts as `review` for status and raises `SPEC_REVIEW_MALFORMED` in
  hygiene only.
- `show` with a failed collection: `rule_status` returns `None` for a `review` rule (as for an unmarked rule); no
  `RULE_REVIEW_TESTED`.

## 5. Verification & Test Plan

- Unit: `packages/devkit-docs/tests/unit/features/documents/test_rule_markers.py` (AC-01),
  `packages/devkit-docs/tests/unit/features/evidence/test_status.py` (AC-02).
- Integration: `packages/devkit-docs/tests/integration/features/evidence/test_report.py` and `test_show.py`
  (AC-03, AC-04, AC-05), `packages/devkit-spec/tests/integration/features/governance/test_hygiene.py` (AC-06); the
  existing summary assertions gain `review=0`.
- E2E: `packages/devkit-docs/tests/e2e/features/evidence/test_evidence.py` summary lines updated and run selectively.
- AC-07: `uv run devkit sync --check` and `rg -n "\[review\]"` over the five assets.
- AC-08: `uv run devkit docs evidence --status unverified -n 0 --format json` and `--status review` compared with the
  judgment table by a scratch script.
- Repository: `just lint`, type checks, `just test-affected`, `uv run devkit rules check`.
