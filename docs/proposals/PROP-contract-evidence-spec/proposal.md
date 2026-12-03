---
id: PROP-contract-evidence-spec
title: Contract evidence backfill for devkit-spec and devkit-adaptive tests
summary: Marks existing devkit-spec and devkit-adaptive tests that verify a capability rule with contract markers, and reports rules without evidence as unverified.
status: reviewing                     # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: L                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: low                  # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
depends_on: [SPEC-contract-test-marker]
boundaries:
  owns:
    - packages/devkit-spec/tests/
    - packages/devkit-adaptive/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/proposal_boundaries/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/reconcile_contract/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_lifecycle/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_progress/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/task_coverage/tests/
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
- Planning turn 1: no spike needed. The marker, rule IDs and `devkit docs evidence` landed with
  `SPEC-contract-test-marker` and `SPEC-capability-rule-ids` (both `completed`); the work is reading rules and tests.

## 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

2. Evidence links live in tests through a pytest marker, for example `@pytest.mark.contract("CAP-X#slug")`,
   validated at collection: an unknown ID fails collection. A coverage report is generated from the markers.

Scope:

- Add `contract` markers to existing devkit-spec and devkit-adaptive tests (the owned paths) for every capability
  rule they verify, whatever its area (answer `dlv-outside-paths`, `by-test-path`).
- Primary target: the 162 rules of the capabilities implemented in devkit-spec or devkit-adaptive, including
  `CAP-GOV-spec-rules`. Report those left without evidence as unverified.

Backfill rules (user, shared by `PROP-contract-evidence-docs`, `PROP-contract-evidence-spec` and
`PROP-contract-evidence-platform`):

- Mark existing tests only. A rule without an existing verifying test is reported unverified; writing new tests is out
  of scope.
- Tag a test only when it actually verifies the rule's stated behavior: marker presence alone promotes a rule to
  `implemented`.
- Use the marker and rule IDs as `SPEC-contract-test-marker` and `SPEC-capability-rule-ids` deliver them.

Sequencing: Depends on `SPEC-contract-test-marker`. Independent of the other backfill proposals.

### Planning decisions

Measured area (worktree HEAD on base `6c65d74b5`; detail in `materials/baseline.md`):

- Target rules: the numbered rules of the DLV capabilities and of `CAP-GOV-spec-rules`. `devkit docs evidence`
  reports 361 delivery rules and 57 governance rules, all uncovered; `CAP-GOV-spec-rules` holds 21 of the 57.
- 162 target rules belong to capabilities whose entrypoints are devkit-spec or devkit-adaptive (DLV adaptive,
  delivery, policy, proposal, baseline, bundle and orchestration capabilities, plus `CAP-GOV-spec-rules`). The other
  220 DLV rules belong to capabilities implemented in devkit-catalog, devkit or tools/devkit-dev, whose tests lie in
  paths `PROP-contract-evidence-platform` owns.
- Split by test path (answer `dlv-outside-paths`, `by-test-path`, Host within the approved decomposition): each
  backfill proposal tags every rule its own owned tests verify. `PROP-contract-evidence-platform` covers the 220 DLV
  rules above and the GOV capabilities implemented in devkit-agt (`CAP-GOV-rules-engine`,
  `CAP-GOV-evaluation-lifecycle`, `CAP-GOV-rule-authoring`); this proposal does not report those as its gap. Its
  owns are unchanged, so no two backfill proposals edit the same files.
- Owned tests: 1934 collected items, 1715 in `packages/devkit-spec/tests`, 108 in `packages/devkit-adaptive/tests`
  and 111 in the five in-source rule test directories. Every `owns` path is tracked in git.

Backfill criteria (Host criteria shared by the three backfill proposals, refined for this area):

1. A test qualifies for a rule only when its assertions would fail if the rule's stated behavior broke. Exercising
   the code path, checking an unrelated output field or only asserting that a command exits `0` is not enough.
2. Prefer the narrowest qualifying tests, at most a few per rule. One test may carry several rule IDs.
3. A class-level or module-level marker (`pytestmark`) only when every test it covers verifies that rule; otherwise
   mark functions. Parametrized cases share the function's marker, so mark a parametrized test only when every case
   verifies the rule.
4. Decide every rule by reading its text and the candidate tests; never tag by name or keyword match alone. A rule
   about agent-facing prose (skill, playbook or role wording) qualifies only through a test asserting that wording or
   its rendered output.
5. A rule with no qualifying test stays uncovered: no new test and no changed test body or assertion. Marker lines
   and the `pytest` import they need are the only test edits.
6. A test in the owned paths carries the ID of every rule it verifies under criteria 1-4, whatever the rule's area
   or capability; the report counts every added tag and gives coverage for the 162 primary rules.

Quality control: Development review checks a sample of tagged pairs against criteria 1-4 (the reviewer reads the
rule and the test); there is no per-pair approval.

Acceptance:

- Every added marker names an existing rule ID, and `pytest --collect-only` on the owned paths succeeds (an unknown
  ID fails collection).
- The final report gives the `devkit docs evidence --area delivery` and `--area governance` before/after counts
  (baseline in `materials/baseline.md`, reproducible in the Development worktree before the first marker); the
  number of tags added, counted over every rule regardless of area, with the tags outside the 162 primary rules
  listed by capability; covered/uncovered per primary capability; and the primary rules left uncovered, reported
  unverified. Rules of capabilities `PROP-contract-evidence-platform` covers are not reported as this proposal's gap.
- No test body, assertion, fixture or non-test file changes; `just test-affected` passes.
- The review sample finds no tagged pair that fails criteria 1-4, or every such pair is untagged before completion.

Development shape: one spec (size L stays). The work is reading, not writing, so Development may run parallel
workers on disjoint sets of test files, for example devkit-adaptive tests, devkit-spec proposal and handoff tests,
devkit-spec workflow and policy tests, and devkit-spec governance tests with the in-source rule tests. Split by
test file, not by capability: one file often verifies rules of several capabilities, and two workers adding markers
to one file would conflict. `dev_effort` stays `medium`: the review sample check carries the quality risk.

Design, domain and operations: unaffected. The change adds pytest markers to existing tests only; no source, CLI,
data model or operational procedure changes (`SPEC-contract-test-marker` owns the marker and its collection check).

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
