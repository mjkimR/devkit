---
id: PROP-proposal-lifecycle-capability-split
title: Split CAP-DLV-proposal-lifecycle into single-capability documents
summary: Splits CAP-DLV-proposal-lifecycle into one capability document per capability and repoints live references, so rule IDs later derive once from final single-capability documents.
status: reviewing                       # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: S                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: low                  # low | medium | high (hint for Planning)
dev_effort: low                       # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
boundaries:
  owns:
    - docs/capabilities/
    - docs/designs/delivery/DESIGN-proposal-handoff/
    - docs/domain/delivery/
    - docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    - docs/decisions/2026-10/20261022-document-id-aliases.md
    - docs/decisions/2026-11/20261102-proposal-handoff.md
    - docs/decisions/2026-11/20261104-namespace-milestone-roots.md
    - docs/decisions/2026-11/20261110-partial-supersession-statements.md
    - docs/decisions/2026-11/20261117-frontmatter-only-decision-status.md
    - specs/2026-11/feedback/20261113-integration-prune-without-proposal.md
    - specs/2026-11/20261116-formal-document-templates/feedback/handoff-skeleton-keeps-proposal-boundary.md
    - specs/2026-11/20261117-handoff-sibling-alias-rewrite/feedback/refs-rewritten-notice-docstring.md
    - specs/2026-11/20261116-formal-docs-feedback-handoff/feedback/proposal-lifecycle-capability-holds-mechanism-detail.md
    - specs/2026-11/20261117-adr-body-metadata-removal/feedback/handoff-leaves-stale-sibling-proposal-aliases.md
  excludes:
    - docs/materials/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-capability-contract-status
workflow: sdd-proposal
---

# [PROP-proposal-lifecycle-capability-split] Split CAP-DLV-proposal-lifecycle into single-capability documents

## 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

The parent found that `CAP-DLV-proposal-lifecycle` mixes three or more capabilities in one document: at 567 lines it
covers proposal handoff, the Host-authorized lifecycle CLI, review briefings with combined acceptance, and the
approach precondition. Rule IDs derived from such a document would have to move again after any split. The resolved
feedback `FB-proposal-lifecycle-capability-holds-mechanism-detail` is relevant history for how much mechanism detail
the capability should hold.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. Technical Spike Questions

- **Q6**: How does `CAP-DLV-proposal-lifecycle` split, and which inbound references need repointing (`devkit docs refs`)?
  Answered in Planning decisions below and `target-docs.md` §1; the split option is settled by the user (q1, option a).

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

1. Capability documents become status-marked target contracts. Existing bold-named numbered rules get stable slug
   IDs, `CAP-X#slug`, derived from the rule name and never from sequence numbers; `devkit docs resolve` and
   `devkit docs refs` address them.

Scope:

- Split `CAP-DLV-proposal-lifecycle` into one CAP document per capability, by command group (user decision, q1 option
  a): CAP-DLV-proposal-authoring (`new`, `padr`, `check`), CAP-DLV-proposal-acceptance (`accept`, `accept-plan`,
  `report`, decision boundaries) and CAP-DLV-proposal-handoff (`handoff`, composed handoff, `prune`). The duplicate
  "Approach precondition" section is deleted; `CAP-DLV-delivery-workflows` already owns that rule.
- CAP-DLV-proposal-handoff is the existing file renamed and keeps `CAP-DLV-proposal-lifecycle` in `aliases`
  (`ADR-document-id-aliases`, `CAP-DOCS-document-model` §3.5 rule 5); it keeps section numbers §4.1 to §4.8.
- Move text without changing rule, interface or code meaning; placement rules for shared text are in
  `target-docs.md` §1.2.
- Repoint every inbound reference in a current document (`target-docs.md` §1.3): the capabilities, design, domain and
  use case named there, and, by `devkit rules fix` plus one manual repair, the five ADRs and five spec feedback files
  that cite the old ID.
- Docs only; completed spec bundles outside `feedback/` and materials stay as written and resolve through the alias.

Planning decisions (host, within the approved scope):

- **Alias holder**: CAP-DLV-proposal-handoff. It holds §4.1 to §4.4, which most inbound citations name (the
  design, domain, four ADRs, the planning rules), so `devkit rules fix` lands those on the right document.
- **Decision records**: `ADR-decision-ledger` makes an alias reference in an ADR a `RULE-document-reference` error
  that `devkit rules fix` rewrites, and `CAP-DOCS-document-model` §3.5 rule 5 puts those ADRs and every spec
  `feedback/` file in the rename's write scope. The boundary therefore owns those ten exact files; the edit is a
  reference repair the spec constitution §2 permits, never a decision change.
- **Successor IDs**: descriptive nouns of the capability, stable for `PROP-capability-rule-ids` slug derivation; no
  sequence or section number in an ID.
- **No PADR**: document structure under existing rules does not meet the `decision-writing` admission criteria.
- **Design and domain impact**: ID repoint only (`target-docs.md` §6); operations unaffected.

Direction item 1 applies here only as the reason for the split: slug IDs are assigned later by
`PROP-capability-rule-ids`.

Sequencing: Must be delivered before `PROP-capability-rule-ids`, so rule slugs derive once from the final single-capability documents.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Assigning rule IDs or changing rule wording beyond what the split needs.
- Changing what a decision or completed spec states; the only edit to those files is the alias reference repair
  named in Scope.

Transition cost is not a constraint (user).

## 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept proposal-lifecycle-capability-split --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff proposal-lifecycle-capability-split`; decisions become ADRs at handoff.
- On rejection: `status: rejected` only, with the user's reason in the commit message; a later hygiene pass writes the
  rejection ADR and deletes the proposal.
