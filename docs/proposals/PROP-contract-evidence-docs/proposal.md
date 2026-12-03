---
id: PROP-contract-evidence-docs
title: Contract evidence backfill for devkit-docs and devkit-viewer tests
summary: Marks existing devkit-docs and devkit-viewer tests that verify a capability rule with contract markers, and reports rules without evidence as unverified.
status: reviewing                     # draft | reviewing | accepted | rejected
created_at: 2026-12-03
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: low                  # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-capability-contract-status
depends_on: [SPEC-contract-test-marker]
boundaries:
  owns:
    - packages/devkit-docs/tests/
    - packages/devkit-viewer/tests/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/capability_rule_ids/tests/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/code_entrypoints/tests/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/decision_supersession/tests/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_summary/tests/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/tests/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/steering_documents/tests/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/traceability_link/tests/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_coverage/tests/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_links/tests/
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-capability-contract-status
workflow: sdd-proposal
---

# [PROP-contract-evidence-docs] Contract evidence backfill for devkit-docs and devkit-viewer tests

## 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

Few capability rules cite their enforcing check, and no test names the rule it verifies. Once the `contract` marker
exists, the existing devkit-docs and devkit-viewer tests need markers so rule status reflects the evidence that is already there.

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

- Add `contract` markers to existing devkit-docs and devkit-viewer tests that verify capability rules in the areas
  mainly DOCS, GOV, SRCH, TRACE and VIEW.
- Report the rules of these areas left without evidence as unverified.

Measured area (Planning, `materials/measurement.md`; baseline 0 covered in every area below):

- Primary rules: the 102 rules of `--area documents` (five CAP-DOCS capabilities) and the 28 of `--area viewer`
  (CAP-VIEW-repository-viewer). CAP-SRCH-document-search and CAP-DOCS-namespaces have no numbered rules.
- Shared rules: CAP-GOV-spec-rules (21) and CAP-TRACE-code-entrypoints (11) are implemented partly in devkit-docs and
  partly in devkit-spec; this proposal tags only its own test directories, and `PROP-contract-evidence-spec` may tag
  the same rules from its tests. The other GOV capabilities (36 rules) are devkit-agt code and get no marker here.
- Tests to read: about 1090 collected items, 619 in `packages/devkit-docs/tests/`, 327 in the 11 docs bundle rule
  test folders and 145 in `packages/devkit-viewer/tests/`.

Tagging criteria (Host criteria shared by the three backfill proposals, refined for this area):

1. A test qualifies only when its assertions would fail if the rule's stated behavior broke; touching the area, calling
   the command or loading the document kind is not enough.
2. Prefer the narrowest test per rule, at most a few per rule; one test may carry several rule IDs.
3. A class- or module-level marker only when every test in it verifies that rule; a parametrized test is tagged on the
   function only when every case verifies the rule.
4. Decide each pair by reading the rule text and the test body, never by matching names. A bundle rule test
   (`RULE-...`) verifies a capability rule only when that capability rule states the check's behavior.
5. A VIEW rule verified only by the viewer frontend's TypeScript tests stays unverified: the marker is pytest-only.
6. A rule whose behavior is enforced only by guidance text (most of CAP-DOCS-documentation-ownership) stays
   unverified unless a test asserts the stated behavior.
7. Do not add `skip` or `xfail` marks or change any assertion to make a tag fit.

Acceptance:

- Every added marker names a capability rule ID that resolves, and collection of the owned test directories passes
  with the plugin active (an invalid marker fails collection).
- No owned test changes beyond adding `contract` markers (and the `pytest` import a marker needs); the owned tests
  pass as before.
- The final report gives `devkit docs evidence --area documents`, `--area viewer`, `--area traceability` and
  `--area governance` rule and covered counts before (all 0, `materials/measurement.md`) and after, and lists the
  primary rules left uncovered (`--uncovered -n 0`) as unverified, naming frontend-only and guidance-only rules as such.
- Development review samples tagged pairs (at least one per tagged capability, and at least ten pairs overall) and
  finds no marker on a test that does not verify its rule; a found non-verifying pair is removed and the reviewer
  widens the sample in that capability.

Development: one spec; size M holds (one change type, about 1090 tests read against 130 primary rules). No split by
area is needed; the development worker may tag the disjoint groups devkit-docs core tests, docs bundle rule tests and
devkit-viewer tests in parallel, since no test file is shared between them. `dev_effort: medium` stays: the work is
reading-heavy, and the review sample is the quality control.

Backfill rules (user, shared by `PROP-contract-evidence-docs`, `PROP-contract-evidence-spec` and
`PROP-contract-evidence-platform`):

- Mark existing tests only. A rule without an existing verifying test is reported unverified; writing new tests is out
  of scope.
- Tag a test only when it actually verifies the rule's stated behavior: marker presence alone promotes a rule to
  `implemented`.
- Use the marker and rule IDs as `SPEC-contract-test-marker` and `SPEC-capability-rule-ids` deliver them.

Sequencing: Depends on `SPEC-contract-test-marker`. Independent of the other backfill proposals.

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
- On acceptance: `devkit spec proposal accept contract-evidence-docs --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff contract-evidence-docs`; decisions become ADRs at handoff.
- On rejection: `status: rejected` only, with the user's reason in the commit message; a later hygiene pass writes the
  rejection ADR and deletes the proposal.
