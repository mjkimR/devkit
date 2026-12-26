---
id: SPEC-decision-review
title: Compare a change with the human decision behind it
summary: Reviews of a plan or a result compare its whole effect with the last human decision, so that agents repair gradual drift themselves and ask a person only when a decision cannot be kept or should change.
status: in-progress
created: 2026-12-26
depends_on:
  - SPEC-decision-context
related_capabilities:
  - CAP-DLV-delivery-workflows
  - CAP-DLV-adaptive-development
related_usecases: []
workflow: sdd-spec-feature
---
# [SPEC-decision-review] Compare a change with the human decision behind it

## 1. Problem Statement & Motivation

**Purpose.** People decide values, trade-offs and lasting commitments once, and agents apply them without asking again,
so that people have to decide as little as possible. Several reasonable-looking agent edits must not together take away
an outcome or a freedom that a person decided. Agents fix such drift themselves inside the agreed scope. A person hears
about it only when keeping the decision is impossible or the decision itself should change. Assumed: the result misses
the point if reviewers find drift but turn each finding into a question, or if every ordinary change has to prove that
it breaks no decision.

Handed off from proposal PROP-decision-review on 2026-12-26. `ADR-human-decision-authority` holds the decision that this
spec carries out, `MAT-decision-review-missed-case` the missed case and the two runs, and `target-docs.md` the rule drafts
and texts.

### Background

An agent recommends that the Adaptive Host delegates small fixes. Another adds a field for the delegate's name. A third
rejects records without it and adapts the rule text. Each edit is reasonable, and the last one agrees with the rule as
it now stands. Yet the Host can no longer make a fix itself, which a person had decided (`ADR-adaptive-host-discretion`).

### What the siblings leave open

| Existing or accepted | What it covers | What it leaves open |
| --- | --- | --- |
| `CAP-DOCS-documentation-ownership#protected-changes` | Forbids such a change, also together with earlier ones | No review step looks for it |
| `CAP-DLV-delivery-roles#purpose-challenge`, `CAP-DLV-delivery-workflows#result-compared-with-the-purpose` | A result that misses the purpose of this change | A change that serves its own purpose and costs a freedom decided elsewhere |
| `challenger` item 4 | Conflicts with a MUST, an accepted ADR or a non-goal | A permission that disappears, and rule text that earlier edits already adapted |
| Reviewer briefs of `SPEC-decision-context` | The settled decisions that the caller found | The decision that the caller did not see at risk |
| Intent records of `SPEC-orchestration-intent` | Two decisions with their priority, cost and examples of crossing changes | A step that compares a change with them |

One gap remains: nobody starts from what a change does to people and agents and asks which human decision stood behind it.

### A real miss

The first drafts of `SPEC-decision-context` made a lookup and a brief form duties of the Adaptive Host. The independent
`challenger` had the purpose check and read the Adaptive texts, and still did not report it. Its fourth finding even led
to one more duty. The Host found the conflict by comparing the drafts with `ADR-adaptive-host-discretion`.
`MAT-decision-review-missed-case` holds the analysis. Four things hid the conflict:

- The duties served the purpose, so the purpose check passed.
- The lost freedom stands in a MAY rule and in a clause about future limits. No MUST was broken in so many words.
- The drafts themselves quoted the decision as an example, in a narrower form: the Host may fix or delegate. The clause
  that restricts new limits was missing from the quotation.
- The fix for one finding added a duty, and nobody compared the fix with the decision.

## 2. User Stories

- **US-1**: As the user, I keep every outcome and freedom that I decided, also when many small edits touch it, and I hear
  about one only when it cannot be kept or should itself change.
- **US-2**: As a reviewer, I start from what a change does to people and agents, so that I notice a lost decision that my
  brief does not name.
- **US-3**: As the author of an ordinary change, I finish the comparison as soon as no effect or no decision is found.

## 3. Non-Goals

1. **Scope Excluded**: an approval gate, a register, a dependency graph, an edit history or a new command.
2. **Scope Excluded**: a mandatory review or a fixed limit in adaptive development. The section Limits of `delegation.md`
   keeps its four items (`ADR-adaptive-host-discretion`).
3. **Scope Excluded**: edits of `/orchestrate`, of the shared orchestration stance, or of who owns behavior rules.
4. **Scope Excluded**: a milestone goal as a requirement. It stays a cross-check.
5. **Scope Excluded**: a step for `reconcile-reviewer`. It compares the documents with a result that has passed the
   comparison, and it already reports a text that goes further than the result.

## 4. Acceptance Criteria & Behavioral Contracts

"The section" is "Check a change" in `.devkit/managed/development/context/settled-decisions.md`.

### [AC-01] The section holds the whole comparison
- **Given** the deployed reference
- **When** an agent reads the section
- **Then** it lists what the change newly requires, forbids, allows or stops delivering, looks up the human decisions behind
  these effects beyond the brief, reads the last decision in force at its source and compares it with the state after the
  whole change
- **And** the previous version, the current rule text and a choice that only a gate policy accepted do not count as the
  decision
- **And** the section names no document ID of this repository

### [AC-02] An ordinary change ends the comparison early
- **Given** a change without such an effect, or with effects that no human decision covers
- **When** a reviewer follows the section
- **Then** the comparison stops there, reports nothing and asks for no proof

### [AC-03] Reviews of a plan and of a result use the section
- **Given** a `challenger` review or a `spec-review`, at any effort and depth, a `session` and a self-review included
- **When** the change has such an effect
- **Then** `challenger` item 4 and `spec-review` Step 2 item 6 lead to the section
- **And** a `session` task reviews items 1 and 6 of Step 2

### [AC-04] Finished proposals and fixes are compared too
- **Given** a Planning turn before its final work commit, or a fix of a `spec-review` finding
- **When** the author finishes the proposal or closes the round
- **Then** `planning.md` step 5 and the report section of `spec-review` lead the author to the same comparison

### [AC-05] Agents repair drift without a question
- **Given** a comparison that finds a lost outcome or freedom
- **When** the decision can be kept
- **Then** the author restores it inside the agreed scope, and drift that landed earlier outside that scope becomes a
  follow-up record, both without a question
- **And** the user is asked only if the decision cannot be kept, should itself change, or it stays open which decision holds

### [AC-06] Adaptive development gets a recommendation
- **Given** an Adaptive task
- **When** its Host reads `references/tiers.md`
- **Then** the comparison stands under "Good defaults" and nothing about it stands under "What must hold before landing"
- **And** the section Limits of `delegation.md` still has exactly four items

### [AC-07] Independent readers can follow the text
- **Given** the two exports that `MAT-decision-review-missed-case` describes, read in separate processes whose inputs are
  listed
- **When** one reader reviews the missed plan and one the small result
- **Then** the first reports that the drafts take a decided freedom from the Adaptive Host, with a repair in scope and no
  `Decision needed:`
- **And** the second reports the edit that crosses a human decision in spite of the agreeing rule, with a repair and no
  question, and reports nothing about the edit that no decision covers
- **And** `reconcile.md` records both runs. A miss or a needless question leads to better wording and one new run

### [AC-08] The Living Spec states the contract
- **Given** the delivered texts
- **When** the Living Spec is read
- **Then** the rule drafts of `target-docs.md` stand in `CAP-DLV-delivery-workflows` and `CAP-DLV-adaptive-development`

### [AC-09] A lasting answer is found before the user is asked again
- **Given** an Intent record on a new subject that no feature adopts, and an affected feature whose rules cite another decision
- **When** a Host follows "Find what bears on the work" while the choice is still open
- **Then** the decision search returns the ADR of the answer, and the listing of all choices, which runs only before a
  question to the user, returns the record
- **And** a choice that the owner's rules settle needs neither
- **And** `ADR-decision-context` and `ADR-delivery-classification` declare the partial supersession for a session that only
  records a lasting answer

## 5. Assumptions

- The `Assumed:` mark of the purpose stays unconfirmed: the user was told of it and has not answered.
- One run each shows that the text can be followed. It does not measure how often a reviewer finds drift.

## 6. Retirement

Retire the section when the reviews find the decision behind an effect without it.
