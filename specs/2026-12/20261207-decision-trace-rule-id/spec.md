---
id: SPEC-decision-trace-rule-id
title: Cite rules by ID in the decision-writing trace example
summary: 'Close FB-decision-trace-example-cites-rule-number: the decision-writing instruction''s restatement-trace example cites a capability rule by number; make it cite by rule ID as capability-writing requires.'
status: in-progress
created: 2026-12-07
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-decision-trace-rule-id] Cite rules by ID in the decision-writing trace example

## 1. Problem Statement & Motivation

The docs bundle's `decision-writing` instruction shows an ADR's restatement trace as "→ `CAP-<AREA>-<slug>` rule 3
(MUST)", and the bundle's decision template scaffolds the trace as "→ `CAP-<AREA>-<slug>` <section or rule>", which ADR
authors fill with a rule number. The `capability-writing` instruction of the same bundle requires a rule citation
in the form `<CAP ID>#<slug>`, never by its number. ADR authors therefore get two conflicting citation forms, and
traces that cite by number neither resolve through `devkit docs refs` nor survive a sibling spec renumbering the
capability's rules.

## 2. User Stories

- **US-1**: As an agent writing an ADR, I want the decision guidance to show a restated capability rule cited by its
  rule ID, so that I follow the one citation form `capability-writing` requires.

## 3. Non-Goals

1. **Scope Excluded**: Existing ADRs under `docs/decisions/` that cite a capability rule by number are not rewritten.
   - **When to Reconsider**: when a spec touches such an ADR for another reason, or a check starts reporting
     number citations in ADR traces.
2. **Scope Excluded**: Capability documents that cite their own or sibling rules by number in rule text are not
   changed; they are not decision guidance.
3. **Scope Excluded**: No rule or check is added to detect number citations in bundle assets.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The decision-writing trace example cites a rule by its rule ID
- **Given** the docs bundle source `instructions/decision-writing.md`
- **When** the Decision Outcome Clauses section is read
- **Then** its trace example is "Exports write UTF-8. → `CAP-<AREA>-<slug>#<rule-slug>` (MUST)."
- **And** `rg -n 'rule [0-9]' <bundle>/instructions/decision-writing.md` reports no match (exit `1`).

### [AC-02] The decision template scaffolds a rule-ID trace
- **Given** the docs bundle source `templates/decision.md`
- **When** the Decision Outcome scaffold is read
- **Then** its trace line is "- <declarative clause>. → `CAP-<AREA>-<slug>#<rule-slug>` (<MUST|SHOULD|MAY>)"
- **And** its guidance comment names the rule ID form for a capability rule, never its number, and keeps
  `ARCH-<id>` with its section for an architecture document.

### [AC-03] Projected copies and pinning tests follow the bundle source
- **Given** the changed bundle sources
- **When** `uv run devkit sync` has run
- **Then** `uv run devkit sync --check` exits `0`
- **And** the tests that pin the trace text assert the rule-ID form and pass.

## 5. Source feedback

- FB-decision-trace-example-cites-rule-number (scope `repo`): resolved by this spec.

## 6. Assumptions

- The decision template has the same defect: its `<section or rule>` placeholder after the capability ID is filled
  with a rule number (existing ADRs show "rule 3 (MUST)"), so it changes with the instruction.
- The test that pins the example text lives in `packages/devkit-spec/tests/`, which tests the docs bundle text; the
  payload's instruction to update a pinning test applies to it as a recorded scope extension.
