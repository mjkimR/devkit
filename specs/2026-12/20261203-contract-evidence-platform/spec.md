---
id: SPEC-contract-evidence-platform
title: Contract evidence backfill for harness, distribution and foundation package tests
summary: Marks existing harness, distribution and foundation package tests that verify a capability rule with contract markers, and reports rules without evidence as unverified.
status: planned
created: 2026-12-03
depends_on:
  - SPEC-contract-test-marker
decomposed_from: PROP-capability-contract-status
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-contract-evidence-platform] Contract evidence backfill for harness, distribution and foundation package tests

## 1. Problem Statement & Motivation

Handed off from proposal PROP-contract-evidence-platform on 2026-12-03.
- **Preserved Materials**: `docs/materials/2026-12/20261203-contract-evidence-platform`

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

- **US-1**: As a developer/agent, I want to implement Contract evidence backfill for harness, distribution and foundation package tests so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- None inherited: the decided direction settles the check; Planning confirms its placement in the reconcile contract rule.

### 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

2. Evidence links live in tests through a pytest marker, for example `@pytest.mark.contract("CAP-X#slug")`,
   validated at collection: an unknown ID fails collection. A coverage report is generated from the markers.

Scope:

- Add `contract` markers to the existing tests under this proposal's owned paths that verify a capability rule, whatever
  the rule's area (host decision applying the user-approved split by test package): mainly the areas DIST, HARN, GATE,
  WT, CMP, COLL, HOST, INT, MCP, CLI, ADV and GEN, plus the DLV and GOV capabilities implemented in `devkit-agt`,
  `devkit-catalog` and `tools/devkit-dev`. The sibling backfill proposals tag only their own test directories, so no
  two of them edit the same file.
- Report the rules of these capabilities left without evidence as unverified.

Backfill rules (user, shared by `PROP-contract-evidence-docs`, `PROP-contract-evidence-spec` and
`SPEC-contract-evidence-platform`):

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

#### Planning decisions

Measured at 6c65d74b5 (`docs/materials/2026-12/20261203-contract-evidence-platform/baseline.md` holds the per-capability counts). The scope follows the owned test
paths, not a rule area (host decision applying the user-approved split by test package).

- **Rules in reach**: about 382 rule IDs, 0 covered, of 685 in the Living Spec:
  - 126 in the 15 capability documents of the areas DIST, HARN, GATE, WT, CMP, COLL, INT, CLI, ADV and GEN. Seven
    documents of these areas carry no rule ID (`CAP-HOST-lifecycle-observation`, `CAP-MCP-runtime-registration`,
    `CAP-HARN-isolated-execution`, `CAP-DIST-context-and-playbooks`, `CAP-DIST-content-packages`,
    `CAP-DIST-manifest-spec`, `CAP-COLL-shared-artifacts`); they have nothing to tag, and adding rule IDs is out of
    scope.
  - 220 in the DLV capabilities implemented in `devkit-catalog`, `devkit-agt` and `tools/devkit-dev`, and 36 in
    `CAP-GOV-rules-engine`, `CAP-GOV-evaluation-lifecycle` and `CAP-GOV-rule-authoring`.
  - A rule of another capability (for example `CAP-DLV-workflow-orchestration` or `CAP-DLV-project-policy`, partly
    implemented in `devkit-agt`) is tagged when an owned test verifies it.
- **Counting**: `devkit docs evidence --area` keeps capabilities whose frontmatter `area` contains the given text, not
  the ID prefix. The area values `distribution`, `harness`, `gate`, `worktree`, `compact`, `collaboration`,
  `integration`, `cli`, `advisory` and `generated` belong to this proposal alone; `delivery` and `governance` are
  shared with the sibling backfill proposals, so their capabilities are counted per capability ID
  (`devkit docs evidence <CAP ID>`).
- **Tests**: about 2,630 test functions in 220 files under the owned `tests/` directories (`packages/devkit` 116
  files, `devkit-dist` 60, `devkit-core` 21, `devkit-catalog` 10, others 13) plus the 16 owned in-source rule test
  directories. Every `owns` path has tracked files; the other in-source rule test directories (`devkit-docs`,
  `devkit-spec`) belong to the sibling backfill proposals.
- **Criteria**: the shared backfill criteria apply unchanged: (1) a test qualifies only when its assertions would fail
  if the rule's stated behavior broke; touching the area is not enough; (2) the narrowest test per rule, at most a
  few per rule, and one test may carry several rule IDs; (3) a class or module marker only when every test in it
  verifies the rule; (4) each pair is decided by reading the rule text and the test, never by name matching; (5)
  quality control is a reviewer sample check of tagged pairs in Development review, not per-pair approval; (6) the
  final report gives the before/after counts. Refinements for this proposal:
  - A rule with several obligations (for example an IF/THEN refusal and its error code) qualifies when the test
    asserts the outcome the rule states; a `MUST NOT` rule needs a test asserting the refusal or absence.
  - A rule that describes agent-facing guidance (many DLV skill-bundle rules) qualifies only through a test asserting
    the shipped content or behavior the rule states; a test that only loads or projects the bundle does not.
  - A rule verified only by a test outside this write scope stays unverified here; the final report names that test
    as a candidate.
  - The change adds only `pytest.mark.contract` markers (decorator, `pytestmark` or a `pytest.param` mark) and an
    `import pytest` where missing; no test body, assertion, fixture, parametrization or source changes.
  - `just test-dist` accepts `devkit-dist` markers without validating them; the workspace collection behind
    `devkit docs evidence` validates every marker.
- **Size**: `L` by the size definition (one feature spec, one task kind, no cross-package design choice), but the
  volume roughly tripled with the package-based scope. The proposal stays one proposal (host decision on question
  `split`; the user may override).
- **Development fan-out**: Development fans the reading out to parallel nested subagents, each owning whole packages
  or whole test files; no two subagents write the same file. The `code-reviewer` sample check still covers every
  touched capability document.
- **Development effort**: `medium` holds: the change spans nine packages and the reviewer sample check of criterion
  (5) needs the independent `code-reviewer` pass.

Acceptance criteria:

1. Every added marker names a resolving rule ID; the workspace collection (`uv run devkit docs evidence`) reports no
   collection error.
2. The diff under the owned paths adds only `contract` markers and missing `import pytest` lines; `just test-affected`
   and `just test-dist` pass.
3. Each tagged pair meets criteria (1) to (4); the `code-reviewer` samples pairs from every touched capability
   document, and each loose tag it finds is removed or corrected before completion.
4. The final report gives before and after `rules` and `covered` per owned area value (`devkit docs evidence --area
   <value>`) and per DLV and GOV capability in reach (`devkit docs evidence <CAP ID>`), lists the rules in reach still
   without evidence as unverified, and names the out-of-scope candidate tests of the refinement above.

Baseline: the before counts are all `covered=0`; a development worker reproduces them in its worktree before adding
markers.

### 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept contract-evidence-platform --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff contract-evidence-platform`; decisions become ADRs at handoff.
- On rejection: `status: rejected` only, with the user's reason in the commit message; a later hygiene pass writes the
  rejection ADR and deletes the proposal.

