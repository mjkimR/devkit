---
reconcile_id: REC-proposal-lifecycle-capability-split
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
    resolution: modified
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
    resolution: modified
  - file: docs/domain/delivery/DOMAIN-delivery-relationships.md
    resolution: modified
  - file: docs/decisions/2026-10/20261022-document-id-aliases.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-proposal-handoff.md
    resolution: modified
  - file: docs/decisions/2026-11/20261104-namespace-milestone-roots.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-partial-supersession-statements.md
    resolution: modified
  - file: docs/decisions/2026-11/20261117-frontmatter-only-decision-status.md
    resolution: modified
related_designs:
  - DESIGN-proposal-handoff
related_domains:
  - DOMAIN-delivery-relationships
formal_docs:
  operations: "none: no OPS document cites the split capability and no symptom, route or action changes; the commands and codes keep their interface"
---

# Reconciliation: `SPEC-proposal-lifecycle-capability-split`

## Contract comparison

The change is documentation only: no package source, test, guide or agent asset changed, so the implementation the
capabilities describe is the base implementation. The comparison is therefore between the base text of the split
document (`git show 9ce43197d:docs/capabilities/delivery/CAP-DLV-proposal-lifecycle.md`) and the three successors.

- **Removed path and its replacement**: `docs/capabilities/delivery/CAP-DLV-proposal-lifecycle.md` was renamed
  (`git mv`) to `docs/capabilities/delivery/CAP-DLV-proposal-handoff.md`, which declares the old ID in `aliases`
  (`ADR-document-id-aliases`); `uv run devkit docs resolve` of the old ID returns `CAP-DLV-proposal-handoff`. The two
  new files `CAP-DLV-proposal-acceptance.md` and `CAP-DLV-proposal-authoring.md` take the acceptance and authoring
  parts; no old folder or duplicate file remains.
- **Statement allocation**: a probe comparing every nonblank base line with the successors lists 37 base lines not
  carried verbatim. Each is one of: the old frontmatter, H1, summary and scope (replaced per successor); the
  Planning-policy and Verification-boundary rules with their subject narrowed and their pointer set to the owning
  section (handoff §4.9, acceptance §4.5); the old H2 headings now numbered (acceptance §4.5 to §4.7); the exit-code
  paragraph restated per successor with only its commands' negative answers; the library import list split per use
  case; the code rows `SPEC_PROPOSAL_SLUG_INVALID`, `SPEC_PROPOSAL_INVALID`, `SPEC_PROPOSAL_NOT_APPROVED`,
  `SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED`, `SPEC_PROPOSAL_WRONG_WORKTREE`, `SPEC_PROPOSAL_UNBOUND`, `ARGUMENT_INVALID`
  and `DOCS_CONFIG_INVALID` restated in each successor whose commands raise them with only that successor's
  condition; the two-command outcome paragraph split into the `[ACCEPTED: ...]` and `[HANDOFF: ...]` outcomes; and
  the deleted "Approach precondition" section. Raisers were checked against the source where a row named no command:
  `ProposalSlugConflictError` is raised by `scaffold.py` (authoring), `ProposalNeedsDecomposeError` by `handoff.py`
  (handoff; `accept-plan` reports the condition under `SPEC_PROPOSAL_APPROVAL_NOT_READY`), and `require_slug` is
  shared by every command (the normalization clause is kept in each successor).
- **Approach precondition**: `CAP-DLV-delivery-workflows` "Adaptive development applicability" states the same
  `SPEC_LIFECYCLE_INACTIVE` MUST for creation, acceptance and handoff and names
  `packages/devkit-spec/tests/integration/features/policy/test_adaptive_dev.py`; each successor's Out-of-Scope names
  it and the `CAP-DLV-proposal-planning` stub points there.
- **Section numbers**: `CAP-DLV-proposal-handoff` keeps §4.1 to §4.8 with their titles and adds §4.9 Composed
  handoff, so every inbound §4.1 to §4.4 and §4.8 citation the alias rewrite landed on it stays exact. The planning
  stubs §4.9 to §4.12 name each successor's corresponding section.

## Reference repair

`uv run devkit rules fix` over the boundary rewrote 57 alias references to `CAP-DLV-proposal-handoff` and added the two
new capabilities to `UC-plan-and-hand-off-a-proposal` `capabilities` (`RULE-traceability-link`). Manual repoints per
`PROP-proposal-lifecycle-capability-split-target` §1.3: the `CAP-DLV-proposal-planning` summary, Out-of-Scope line and
stubs; the `accept-plan` row of `CAP-DLV-delivery-workflows`; rule 4 of `CAP-DLV-project-policy`; three command rows in
`CAP-HARN-command-mount`; `DESIGN-proposal-handoff` "Handoff order" and "Authority boundary" now cite §4.9;
`ADR-namespace-milestone-roots` now cites `CAP-DLV-proposal-authoring` §4.1 for `--milestone`; the `target` field of
`FB-proposal-lifecycle-capability-holds-mechanism-detail`. The five ADRs and five feedback files changed only in the
cited ID (and the milestone section number); their plain-text quotes of the old ID stay. Completed spec bundles
outside `feedback/`, `docs/materials/` and `docs/proposals/` are unchanged and resolve through the alias.

## Formal responsibility impact

- **Design**: `DESIGN-proposal-handoff` changes only its owner citations; the walk-through, its order and its
  source identity are unchanged.
- **Domain**: `DOMAIN-delivery-relationships` changes only the owner ID of the handoff transformation (§4.1); no
  relationship, cardinality or example changes.
- **Operations**: unaffected (frontmatter reason).

## Entrypoints

`devkit spec entrypoints derive` reports no candidate (the boundaries are documents only). The successors carry the
entrypoints the blueprint §1.2 assigns: `features/delivery/cli/proposals.py` in all three, plus `handoff.py`,
`accept.py` and `scaffold.py` respectively.

## Source feedback

`FB-proposal-lifecycle-capability-holds-mechanism-detail` is already resolved; this change only repoints its `target`
and ID references. No new feedback.
