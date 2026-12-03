---
id: SPEC-contract-evidence-spec
title: Contract evidence backfill for devkit-spec and devkit-adaptive tests
summary: Marks existing devkit-spec and devkit-adaptive tests that verify a capability rule with contract markers, and reports rules without evidence as unverified.
status: in-progress
created: 2026-12-03
depends_on:
  - SPEC-contract-test-marker
decomposed_from: PROP-capability-contract-status
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-contract-evidence-spec] Contract evidence backfill for devkit-spec and devkit-adaptive tests

## 1. Problem Statement & Motivation

Handed off from proposal PROP-contract-evidence-spec on 2026-12-03.

- **Preserved Materials**: `docs/materials/2026-12/20261203-contract-evidence-spec`

`SPEC-contract-test-marker` delivered the `contract` pytest marker and `devkit docs evidence`, and
`SPEC-capability-rule-ids` gave every numbered capability rule a stable capability rule ID (CAP-X#slug, plain text). No existing test carries a
marker yet, so `devkit docs evidence` reports all 361 delivery and 57 governance rules as uncovered even where a test
already verifies the rule. This spec tags the existing devkit-spec and devkit-adaptive tests that verify a rule, so
rule status reflects the evidence that is already there, and reports the rules still without evidence as unverified.

Primary target: the 162 numbered rules of the capabilities whose entrypoints are devkit-spec or devkit-adaptive
(`CAP-DLV-adaptive-assignments`, `CAP-DLV-adaptive-development`, `CAP-DLV-delivery-roles`,
`CAP-DLV-delivery-workflows`, `CAP-DLV-project-policy`, `CAP-DLV-proposal-acceptance`,
`CAP-DLV-proposal-authoring`, `CAP-DLV-proposal-handoff`, `CAP-DLV-proposal-planning`,
`CAP-DLV-sdd-baseline-adoption`, `CAP-DLV-spec-bundles`, `CAP-DLV-workflow-orchestration` and
`CAP-GOV-spec-rules`). A test in the owned paths also carries the ID of any other rule it verifies.

## 2. User Stories

- **US-1**: As an agent reading a capability, I want each rule's status to come from the tests that already verify
  it, so that I can tell verified rules from unverified ones without reading the test suite.
- **US-2**: As the project owner, I want the rules of the devkit-spec and devkit-adaptive capabilities that no test
  verifies listed as unverified, so that the evidence gap is measured instead of anecdotal.

## 3. Non-Goals

1. **Scope Excluded**: writing new tests, or changing a test body, assertion, fixture, skip or xfail.
2. **Scope Excluded**: tagging a test that only touches a rule without verifying it.
3. **Scope Excluded**: hand-maintained status documents or status fields; stored reports, test results or per-rule
   verification SHAs.
4. **Scope Excluded**: blocking checks for planned rules without work, and usecase-derived status in the viewer.
5. **Scope Excluded**: tests outside the owned paths, and the gaps of the capabilities `PROP-contract-evidence-platform`
   covers (the 220 DLV rules implemented in devkit-catalog, devkit or tools/devkit-dev, and
   `CAP-GOV-rules-engine`, `CAP-GOV-evaluation-lifecycle`, `CAP-GOV-rule-authoring`).
6. **Scope Excluded**: source code, `docs/` and `.devkit/managed/` changes.

## 4. Acceptance Criteria & Behavioral Contracts

The backfill criteria of section 5 define a verifying test: its assertions would fail if the rule's stated behavior
broke; the narrowest few tests per rule; a class or module marker only when every covered test verifies; a
parametrized test only when every case verifies; an agent-prose rule only through a test asserting the wording or its
rendered output; decided by reading the rule and the test, never by name match.

### [AC-01] Every added marker names an existing rule and collection succeeds

- **Given** the owned test paths with the added `contract` markers
- **When** `uv run pytest --collect-only -q` runs on the workspace
- **Then** it exits `0` with no collection error, so every marker argument resolves to an existing capability rule ID

### [AC-02] Only marker lines and the pytest import change

- **Given** the diff from the handoff commit `0073a5806` to the final head
- **When** the test files in it are compared line by line
- **Then** every added line is a `@pytest.mark.contract(...)` decorator (one or more lines), a `pytestmark` assignment
  holding a contract marker or an `import pytest` line, no line is removed, no non-test file outside the unit
  directory changes, and `just test-affected` exits `0` apart from the pre-existing failures the final report names

### [AC-03] Tagged pairs verify their rule

- **Given** the tagged test and rule pairs
- **When** the code review samples at least one pair per tagged capability and at least ten pairs overall, reading the
  rule text and the test
- **Then** every sampled pair meets the backfill criteria, or the failing pair's marker is removed and that
  capability's sample widened before completion

### [AC-04] The final report gives the evidence counts

- **Given** the baseline of `docs/materials/2026-12/20261203-contract-evidence-spec/baseline.md` reproduced at the
  handoff commit (delivery 361 rules, 0 covered; governance 57 rules, 0 covered)
- **When** `uv run devkit docs evidence --area delivery -n 0 --format json` and `--area governance` run at the final
  head
- **Then** the final change report gives the before and after covered and uncovered counts for both areas, the total
  number of tags added over every rule, the tags outside the 162 primary rules by capability, covered and uncovered
  counts per primary capability, and every primary rule left uncovered, reported unverified

## 5. Planning decisions carried from the proposal

Backfill criteria (Host, shared by the three backfill proposals):

1. A test qualifies for a rule only when its assertions would fail if the rule's stated behavior broke. Exercising
   the code path, checking an unrelated output field or only asserting that a command exits `0` is not enough.
2. Prefer the narrowest qualifying tests, at most a few per rule. One test may carry several rule IDs.
3. A class-level or module-level marker (`pytestmark`) only when every test it covers verifies that rule; otherwise
   mark functions. Mark a parametrized test only when every case verifies the rule.
4. Decide every rule by reading its text and the candidate tests; never tag by name or keyword match alone. A rule
   about agent-facing prose (skill, playbook or role wording) qualifies only through a test asserting that wording or
   its rendered output.
5. A rule with no qualifying test stays uncovered: no new test and no changed test body or assertion.
6. A test in the owned paths carries the ID of every rule it verifies under criteria 1-4, whatever the rule's area.

Development shape: parallel workers on disjoint sets of test files, split by file, never by capability.
`dev_effort` stays `medium`; the review sample carries the quality risk.

## 6. Assumptions

1. The handoff premises hold at base `0073a5806`: the baseline reproduces exactly (delivery 361/0, governance 57/0,
   7670 collected tests project-wide, 685 rules across all areas) and the 162 primary rules are those the baseline
   material lists.
2. Rules of other areas a test verifies are tagged under criterion 6 and counted among the tags outside the 162
   primary rules.
