---
reconcile_id: REC-opt-in-contract-evidence
status: resolved
targets:
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-deep-research.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-design-exploration.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-idea-discovery.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-performance-pass.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-release-handbook.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-review-refactor.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-test-management.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-documentation-ownership.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-design.md
    resolution: modified
  - file: docs/decisions/2026-12/20261204-review-rule-status.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-opt-in-contract-links.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-warning-contract-validation.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: guides/INSTALL_GUIDE.md
    resolution: modified
  - file: packages/devkit-docs/README.md
    resolution: modified
formal_docs:
  design: "none: the three DESIGN documents (DESIGN-distribution-file-directory-replacement, DESIGN-proposal-handoff, DESIGN-workflow-stage-evaluation) state nothing about contract markers, rule status or the evidence index; the index format stays in CAP-DOCS-contract-evidence section 4.5"
  domain: "none: the DOMAIN documents under docs/domain/ hold no statement on rule status or contract links; the glossary entries Contract marker and Rule status are the only domain statements and are updated here"
  operations: "none: OPS-assignment-attention-routing, the only operations document, covers assignment routing, not test collection or contract evidence"
---

# Reconciliation: `SPEC-opt-in-contract-evidence`

## Contract comparison

The targets follow the diff `2caa9381c..HEAD`; the blueprint is `PROP-opt-in-contract-evidence-target`.

- `CAP-DOCS-contract-evidence`: every planned rule of this spec landed and lost its marker. Section 3.1 rule 4
  **Validation at collection** now holds the warning text (rule ID `validation-at-collection` kept) and matches
  `packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py` (`ContractMarkerWarning`, `_warn`, one
  `item.warn` per problem) and `features/evidence/usecases/validate.py` (a test with a bad argument keeps its valid
  links; problems in collection order). Rules 7 **Escalated warning**, 8 **Project lookup warning** and 9 **Strict
  validation** match the escalation catch, the single lookup warning on the first marked item and the strict branch
  (`--contract-strict`, ini `contract_strict`, and index mode with a failing lookup). Rule 3 **Activation** names the
  new options; rule 6 **Opt-out** covers warnings and collection errors. Section 3.2 rule 4 matches the `invalid`
  stash and `InvalidLink` in `models/evidence.py`. Section 3.3 rules 8 and 9 match `EvidenceReport.areas`,
  `[EVIDENCE_AREA: ...]`/`summary.areas` in `cli/commands.py` and `_marker_notices` in `usecases/report.py`. Section
  3.4 now reads 1 **Computed status** (`services/status.py`, `linked`/`unlinked`), 2 **Status selection** (`RETIRED`
  fixes), 3 and 4 unchanged; **Tested review marker**, **Review in reports** and **Marker review** are removed with
  `RuleReviewTestedNotice`. The sibling planned rules of section 3.4 moved from 10 and 11 to 5 and 6 without text
  change. Sections 1, 2, 3.5 rule 3, 4.1, 4.3 to 4.7 and 5 follow the blueprint; 3.7 rule 14 now cites 3.3 rule 9
  and 4.5 instead of the work item.
- Two wording corrections against the planned text, both to match behavior already stated elsewhere: rule 8 drops
  the example "no devkit project contains pytest's rootpath", because `find_project_root` then falls back to the
  directory itself and rule 4's "a project with no capability documents" case applies (every argument warns with
  `DOCS_ID_UNRESOLVED`); rule 1 **Marker form** reads "a test that names the rules it checks MUST do so with", since
  a link is optional (`ADR-opt-in-contract-links` clause 6).
- `CAP-DOCS-document-model` section 3.6 rules 8 to 10 and section 2 name only `planned` and `partial`; the parser
  (`features/documents/models/rules.py`) reads `[review]` at the marker position as rule text, and
  `devkit_docs.features.documents` exports no `REVIEW`.
- `CAP-GOV-spec-rules` section 3.18 lost the `SPEC_REVIEW_MALFORMED` bullet with `ReviewMalformedNotice`
  (`devkit_spec/base/errors.py`) and the branch in `features/governance/usecases/hygiene.py`.
- `CAP-DLV-delivery-workflows` rule 15 lost the two evidence-obligation sentences; `spec-sync`,
  `reconcile-reviewer` and `spec-review` in the `spec` bundle lost the matching steps, and
  `CAP-HARN-agent-guidance` drops `docs evidence` from the `spec-sync` command list.
- `CAP-DLV-drift-reconciliation` section 3 items 2 and 3 and the `maintenance` bundle playbook
  `drift-reconciliation.md` read collected tests as supporting evidence and a rule without a counted test as neither
  a mismatch nor a coverage gap.
- 136 rule lines in 14 capabilities lost their `[review]` marker and nothing else (the 137th sat on **Marker
  review**, deleted above). Measured before at `2caa9381c` with `devkit docs evidence -n 0 --format json`: rules
  803, implemented 593, review 137, planned 73. After at the reconcile head: rules 797, linked 597, unlinked 136,
  planned 64, partial 0, no notices. The six removed rules and nine landed planned rules account for the change;
  `unlinked` equals the 136 stripped rules plus the 0 unverified before.
- Decisions: `ADR-review-rule-status` is `status: superseded` with `superseded_by: ADR-opt-in-contract-links`, and
  `ADR-opt-in-contract-links` states the whole replacement; the partial pointers in `ADR-computed-rule-status`,
  `ADR-rule-show`, `ADR-contract-marker-plugin`, `ADR-collected-rule-evidence` and `ADR-capability-rule-ids` were
  written at handoff and match their statements (`RULE-decision-supersession` passes). Both promoted ADRs drop
  "pending plan-accept".
- `docs/steering/glossary.md` (**Contract marker**, **Rule status**), `ARCH-05-2-components` (the evidence row says
  warning by default), `packages/devkit-docs/README.md` and `guides/INSTALL_GUIDE.md` (warning by default,
  `--contract-strict`, `filterwarnings = error`, the opt-out, managed rule tests warning in consumer projects) follow
  `ADR-warning-contract-validation` clause 9.

## Unaffected

- Use cases: no use case states rule status, contract links or evidence output.
- `docs/development/ci-cd.md`, `.github/workflows/ci.yml` and every `pyproject.toml` stay unchanged
  (`ADR-warning-contract-validation` clause 8); `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py`
  passes unchanged.

## Entrypoints

`CAP-DOCS-contract-evidence` lists `adapters/pytest_plugin.py` and `features/evidence/`, which hold every changed
evidence source file; the other changed sources are covered by their capabilities' existing entrypoints. No
entrypoint changes.

## Source feedback and deferred work

- No source feedback was carried from the proposal.
- `FB-managed-rule-tests-carry-devkit-rule-ids` stays open: changing `devkit rules test` is a Non-Goal; the consumer
  note in the README and install guide covers its effect.
- `FB-padr-whole-supersession-needs-partial-statement` stays open: it concerns PADR authoring in Planning, outside
  this spec.
