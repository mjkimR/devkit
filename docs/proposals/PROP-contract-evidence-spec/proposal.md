---
id: PROP-contract-evidence-spec
title: Contract evidence backfill for devkit-spec and devkit-adaptive tests
summary: Marks existing devkit-spec and devkit-adaptive tests that verify a capability rule with contract markers, and reports rules without evidence as unverified.
status: draft                         # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: L                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: low                  # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
depends_on: [PROP-contract-test-marker]
boundaries:
  owns:
    - packages/devkit-spec/tests/
    - packages/devkit-adaptive/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/code_entrypoints/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/document_reference/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/document_summary/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/id_convention/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/proposal_boundaries/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/reconcile_contract/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_format/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_lifecycle/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_progress/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/steering_documents/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/task_coverage/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/traceability_link/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/ux_coverage/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/ux_links/tests/
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-capability-contract-status
workflow: sdd-proposal
---

# [PROP-contract-evidence-spec] Contract evidence backfill for devkit-spec and devkit-adaptive tests

## 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

Few capability rules cite their enforcing check, and no test names the rule it verifies. Once the `contract` marker
exists, the existing devkit-spec and devkit-adaptive tests need markers so rule status reflects the evidence that is already there.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. Technical Spike Questions

- None inherited: the decided direction settles the check; Planning confirms its placement in the reconcile contract rule.

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

2. Evidence links live in tests through a pytest marker, for example `@pytest.mark.contract("CAP-X#slug")`,
   validated at collection: an unknown ID fails collection. A coverage report is generated from the markers.

Scope:

- Add `contract` markers to existing devkit-spec and devkit-adaptive tests that verify capability rules in the areas
  DLV and the GOV rules of the spec bundle.
- Report the rules of these areas left without evidence as unverified.

Backfill rules (user, shared by `PROP-contract-evidence-docs`, `PROP-contract-evidence-spec` and
`PROP-contract-evidence-platform`):

- Mark existing tests only. A rule without an existing verifying test is reported unverified; writing new tests is out
  of scope.
- Tag a test only when it actually verifies the rule's stated behavior: marker presence alone promotes a rule to
  `implemented`.
- Use the marker and rule IDs as `PROP-contract-test-marker` and `PROP-capability-rule-ids` deliver them.

Sequencing: Depends on `PROP-contract-test-marker`. Independent of the other backfill proposals.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Writing new tests or changing test behavior.
- Tagging tests that only touch a rule without verifying it.

Transition cost is not a constraint (user).

## 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept contract-evidence-spec --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff contract-evidence-spec`; decisions become ADRs at handoff.
- On rejection: `status: rejected` only, with the user's reason in the commit message; a later hygiene pass writes the
  rejection ADR and deletes the proposal.
