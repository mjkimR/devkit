---
id: PROP-capability-rule-ids
title: Stable slug IDs for capability rules, addressable by resolve and refs
summary: Gives every bold-named capability rule a stable CAP-X#slug ID derived from its name and makes devkit docs resolve and refs address it, so evidence and lookup can point at single rules.
status: draft                         # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: L                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
depends_on: [PROP-proposal-lifecycle-capability-split]
boundaries:
  owns:
    - packages/devkit-docs/src/devkit_docs/
    - docs/capabilities/
    - packages/devkit-docs/tests/
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-capability-contract-status
workflow: sdd-proposal
---

# [PROP-capability-rule-ids] Stable slug IDs for capability rules, addressable by resolve and refs

## 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

Rules in capability documents are bold-named and numbered but have no address of their own: references, evidence and
lookups can only point at a whole document. Sequence numbers change when rules are inserted, so they cannot serve as
stable IDs.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. Technical Spike Questions

- **Q1**: Slug derivation: how does a rule name map to `CAP-X#slug` (normalization, collision handling inside one document), and what happens to a slug when a rule is renamed (alias, `devkit rules fix` rewrite, or a check)?
- **Q5**: Which feature owns rule-ID resolution in `devkit docs resolve` and `devkit docs refs`, and which `feature_dependencies` edges in `.devkit/architecture.toml` that requires? (The lookup and report part of the parent's Q5 belongs to `PROP-rule-status-lookup`.)

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

1. Capability documents become status-marked target contracts. Existing bold-named numbered rules get stable slug
   IDs, `CAP-X#slug`, derived from the rule name and never from sequence numbers; `devkit docs resolve` and
   `devkit docs refs` address them.
9. The document-level capability `status` (`draft | active | deprecated`) keeps its lifecycle meaning, distinct from
   computed rule status.

Scope:

- Derive `CAP-X#slug` from each bold rule name: normalization, collisions inside one document, and rename behavior.
- Extend the document model and `devkit docs resolve`/`devkit docs refs` to rule IDs.
- Add a `RULE-*` check for rule-ID validity and uniqueness.
- Update the `capability-writing` instruction and the capability template.
- Apply across all CAP documents wherever derivation needs rule-name edits.

Sequencing: Depends on `PROP-proposal-lifecycle-capability-split`. Precedes `PROP-contract-test-marker` and `PROP-planned-rule-markers`.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Status, evidence markers, planned markers or the rule lookup (sibling proposals).

Transition cost is not a constraint (user).

## 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept capability-rule-ids --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff capability-rule-ids`; decisions become ADRs at handoff.
- On rejection: `status: rejected` only, with the user's reason in the commit message; a later hygiene pass writes the
  rejection ADR and deletes the proposal.
