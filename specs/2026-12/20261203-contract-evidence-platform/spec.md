---
id: SPEC-contract-evidence-platform
title: Contract evidence backfill for harness, distribution and foundation package tests
summary: Marks existing harness, distribution and foundation package tests that verify a capability rule with contract markers, and reports rules without evidence as unverified.
status: in-progress
created: 2026-12-03
depends_on:
  - SPEC-contract-test-marker
decomposed_from: PROP-capability-contract-status
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-contract-evidence-platform] Contract evidence backfill for harness, distribution and foundation package tests

## 1. Problem Statement & Motivation

Handed off from proposal PROP-contract-evidence-platform on 2026-12-03.
- **Preserved Materials**: `docs/materials/2026-12/20261203-contract-evidence-platform` (`baseline.md`: per-capability
  rule counts measured at 6c65d74b5)

### 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. The Living Spec then held 59 CAP
documents (about 14k lines) with 654 bold-named numbered rules, only 33 of which cite their enforcing check.

Few capability rules cite their enforcing check, and no test names the rule it verifies. Once the `contract` marker
exists, the existing harness, distribution and foundation package tests need markers so rule status reflects the evidence that is already there.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. User Stories

- **US-1**: As an agent reading a capability, I want the existing harness, distribution and foundation package tests
  that verify a rule to carry a `contract` marker naming it, so that `devkit docs evidence` shows which rules already
  have evidence and which have none.
- **US-2**: As the owner of the Living Spec, I want the rules in reach that no owned test verifies reported as
  unverified, with the verifying tests outside this scope named as candidates, so that evidence gaps are measurable.

## 3. Non-Goals

1. **Scope Excluded**: writing new tests or changing test behavior: no new test function, assertion, fixture,
   parametrization, skip or xfail.
2. **Scope Excluded**: tagging a test that only touches a rule without verifying it, or tagging by name matching.
3. **Scope Excluded**: source code, `docs/` (including adding rule IDs to the seven capability documents of these
   areas that carry none), hand-maintained status documents or fields, stored reports, test results or per-rule
   verification SHAs, and blocking checks for rules without evidence.
4. **Scope Excluded**: test directories of `devkit-docs`, `devkit-viewer`, `devkit-spec` and `devkit-adaptive`
   (owned by the sibling backfill units PROP-contract-evidence-docs and PROP-contract-evidence-spec).

## 4. Acceptance Criteria & Behavioral Contracts

The rules in reach are the 126 rules of the 15 platform-area capabilities, the 220 rules of the ten DLV capabilities
and the 36 rules of `CAP-GOV-rules-engine`, `CAP-GOV-evaluation-lifecycle` and `CAP-GOV-rule-authoring` listed in the
preserved `baseline.md`, plus any rule of another capability (for example `CAP-DLV-workflow-orchestration` or
`CAP-DLV-project-policy`) that an owned test verifies.

A test qualifies for a rule only when (1) its assertions would fail if the rule's stated behavior broke; (2) it is
among the narrowest few tests for that rule; (3) a class, module or parametrized marker covers only tests or cases
that every one verify the rule; (4) the pair was decided by reading the rule text and the test. A `MUST NOT` rule
needs a test asserting the refusal or absence; a rule describing agent-facing guidance qualifies only through a test
asserting the shipped content or behavior the rule states, never one that only loads or projects a bundle.

### [AC-01] Every marker resolves and the workspace collects
- **Given** the change applied to the owned test paths
- **When** `uv run devkit docs evidence -n 0 --format json` and `uv run pytest --collect-only -q` run from the
  repository root
- **Then** both exit `0` with no collection error, and every added marker argument is a rule ID of the form
  `<CAP ID>#<slug>` that resolves

### [AC-02] The diff adds only contract markers
- **Given** `git diff ae8b585b0` restricted to the owned test paths
- **When** it is inspected line by line
- **Then** every added line is a `pytest.mark.contract(...)` decorator, `pytestmark` entry or `pytest.param` mark
  (with its continuation lines) or an `import pytest` line, and no line is removed except one a `pytestmark` or
  `marks=` argument rewrites to add the marker
- **And** `just test-affected --base ae8b585b0` and `just test-dist` pass, apart from the known pre-existing failures
  named in the final report

### [AC-03] Tagged pairs meet the criteria under a sampled review
- **Given** the tagged pairs
- **When** the `code-reviewer` samples at least one pair from every touched capability document against criteria
  (1) to (4)
- **Then** each loose tag it finds is removed or corrected before completion, and the sample is widened in each
  capability where one was found

### [AC-04] The final report gives the evidence counts and gaps
- **Given** the before counts reproduced at ae8b585b0 (all `covered=0`)
- **When** the final change report is written
- **Then** it gives before and after `rules` and `covered` per owned area value (`distribution`, `harness`, `gate`,
  `worktree`, `compact`, `collaboration`, `host`, `integration`, `mcp`, `cli`, `advisory`, `generated`) from
  `devkit docs evidence --area <value>` and per DLV and GOV capability in reach from `devkit docs evidence <CAP ID>`
- **And** it lists the rules in reach still without evidence as unverified and names the verifying tests found
  outside the write scope as candidates

## 5. Source feedback

- `FB-evidence-area-filter-no-match-silent` (repo): measured per frontmatter area value as its workaround; stays open
  for a later `devkit docs evidence` change.

## 6. Assumptions

1. The proposal premises hold at ae8b585b0: the rule counts reproduce `baseline.md` exactly (382 rules in reach, 0
   covered, 7,670 collected items), and `devkit sync --check` reports no drift.
2. A bundle rule test under `src/` that gains a marker is a bundle source; any tracked `devkit sync` output it causes
   is committed as `(sync output)`.
