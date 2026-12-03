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
  excludes:
    - docs/decisions/
    - specs/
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

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

1. Capability documents become status-marked target contracts. Existing bold-named numbered rules get stable slug
   IDs, `CAP-X#slug`, derived from the rule name and never from sequence numbers; `devkit docs resolve` and
   `devkit docs refs` address them.

Scope:

- Split `CAP-DLV-proposal-lifecycle` into one CAP document per capability (handoff; Host-authorized lifecycle CLI;
  review briefings and combined acceptance; approach precondition).
- Keep the old ID as an alias on the primary successor (`ADR-document-id-aliases`).
- Repoint live inbound references, including `CAP-DLV-proposal-planning`, `DESIGN-proposal-handoff`,
  `DOMAIN-delivery-relationships`, `CAP-DLV-spec-bundles`, `CAP-DLV-delivery-workflows`, `CAP-DLV-project-policy` and
  `CAP-HARN-command-mount`; confirm the set with `devkit docs refs` at Planning.
- Docs only; `specs/` history stays unchanged.

Direction item 1 applies here only as the reason for the split: slug IDs are assigned later by
`PROP-capability-rule-ids`.

Sequencing: Must be delivered before `PROP-capability-rule-ids`, so rule slugs derive once from the final single-capability documents.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Assigning rule IDs or changing rule wording beyond what the split needs.
- Rewriting completed specs or decisions that cite the old ID.

Transition cost is not a constraint (user).

## 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept proposal-lifecycle-capability-split --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff proposal-lifecycle-capability-split`; decisions become ADRs at handoff.
- On rejection: `status: rejected` only, with the user's reason in the commit message; a later hygiene pass writes the
  rejection ADR and deletes the proposal.
