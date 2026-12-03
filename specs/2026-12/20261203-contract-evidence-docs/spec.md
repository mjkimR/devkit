---
id: SPEC-contract-evidence-docs
title: Contract evidence backfill for devkit-docs and devkit-viewer tests
summary: Marks existing devkit-docs and devkit-viewer tests that verify a capability rule with contract markers, and reports rules without evidence as unverified.
status: in-progress
created: 2026-12-03
depends_on:
  - SPEC-contract-test-marker
decomposed_from: PROP-capability-contract-status
related_capabilities:
  - CAP-DOCS-contract-evidence
  - CAP-DOCS-document-lookup
  - CAP-DOCS-document-model
  - CAP-DOCS-document-search
  - CAP-DOCS-documentation-ownership
  - CAP-VIEW-repository-viewer
  - CAP-GOV-spec-rules
  - CAP-TRACE-code-entrypoints
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-contract-evidence-docs] Contract evidence backfill for devkit-docs and devkit-viewer tests

## 1. Problem Statement & Motivation

Handed off from proposal PROP-contract-evidence-docs on 2026-12-03.
- **Preserved Materials**: `docs/materials/2026-12/20261203-contract-evidence-docs` (area measurement and baseline).

`SPEC-contract-test-marker` delivered the `contract` pytest marker and the `devkit docs evidence` report, but no
existing test carries a marker, so every capability rule reports zero evidence even where a test already verifies it.
The measured baseline is 0 covered rules in each of `--area documents` (102 rules), `viewer` (28), `traceability`
(11) and `governance` (57). This spec marks the existing devkit-docs, docs bundle rule and devkit-viewer tests that
verify a capability rule, so the report reflects the evidence that already exists, and lists the primary rules left
without evidence as unverified.

Primary rules are the 102 CAP-DOCS rules and the 28 CAP-VIEW-repository-viewer rules. CAP-GOV-spec-rules and
CAP-TRACE-code-entrypoints are shared with `PROP-contract-evidence-spec`: this spec tags them only from its own test
directories. The other governance capabilities are devkit-agt code and get no marker here.

## 2. User Stories

- **US-1**: As an agent reading a capability, I want `devkit docs evidence` to list the existing tests that verify
  each devkit-docs and devkit-viewer rule, so that I can tell verified rules from unverified ones without reading
  the test suites.
- **US-2**: As a maintainer, I want the rules left without a verifying test listed as unverified, with frontend-only
  and guidance-only rules named as such, so that evidence gaps are measurable.

## 3. Non-Goals

1. **Scope Excluded**: writing new tests, changing any assertion or test behavior, and adding `skip` or `xfail`
   marks; a rule without an existing verifying test stays unverified.
2. **Scope Excluded**: tagging tests that only touch a rule's area, call its command or load its document kind
   without asserting the rule's stated behavior.
3. **Scope Excluded**: tests outside the owned directories (devkit-spec, devkit-agt and other packages), the viewer
   frontend's TypeScript tests (the marker is pytest-only), and any Living Spec, source or capability text change.
4. **Scope Excluded**: hand-maintained status documents or fields, stored reports or results, blocking checks for
   unverified rules and a usecase-derived status display in the viewer.

## 4. Acceptance Criteria & Behavioral Contracts

Tagging criteria used by every criterion below: a test qualifies only when its assertions would fail if the rule's
stated behavior broke; prefer the narrowest few tests per rule (one test may carry several IDs); a class- or
module-level marker only when every test in it verifies the rule, and a parametrized function only when every case
does; each pair is decided by reading the rule text and the test body, never by name matching; a bundle rule test
(`RULE-...`) counts only when the capability rule states that check's behavior.

### [AC-01] Every added marker resolves and the owned tests collect

- **Given** the owned test directories with the added `contract` markers
- **When** `uv run pytest --collect-only -q` runs from the repository root with the `devkit-contract` plugin active
- **Then** it exits `0` with no collection error, and every marker argument is a rule ID of a capability that
  resolves

### [AC-02] Only markers are added and the owned tests pass as before

- **Given** the diff of the owned test paths from base `5885d790b`
- **When** the diff is read and `just test-affected --base 5885d790b` runs
- **Then** every added line is a `@pytest.mark.contract(...)` decorator, a `pytestmark` assignment holding one, or
  an `import pytest` the marker needs; no assertion, test, `skip` or `xfail` line is added, changed or removed; and
  the affected tests pass apart from the known pre-existing failures named in the final report

### [AC-03] Each marker verifies its rule

- **Given** the added markers
- **When** the Development review samples tagged test and rule pairs, at least one per tagged capability and at
  least ten overall
- **Then** each sampled test's assertions would fail if its rule's stated behavior broke; a non-verifying pair found
  is removed and the sample in that capability widened until no non-verifying pair remains in it

### [AC-04] Evidence counts and unverified rules are reported

- **Given** the tagged tree
- **When** `uv run devkit docs evidence --area <area> -n 0` runs for `documents`, `viewer`, `traceability` and
  `governance`
- **Then** each exits `0`, the covered count of `documents` and `viewer` is greater than the baseline 0, and the
  final change report gives each area's rule and covered counts before and after and lists every primary rule still
  uncovered as unverified, naming the frontend-only and guidance-only ones as such
