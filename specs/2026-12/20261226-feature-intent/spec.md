---
id: SPEC-feature-intent
title: Record Intent for recurring feature trade-offs
summary: Let a person settle a recurring trade-off once. Agents record it from decisions already made, act on it without asking again and ask only when a choice is uncovered, in conflict or would change it.
status: planned
created: 2026-12-26
depends_on:
  - SPEC-human-decision-authority
  - SPEC-purpose-grouped-docs
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-feature-intent] Record Intent for recurring feature trade-offs

## 1. Problem Statement & Motivation

Handed off from proposal PROP-feature-intent on 2026-12-26.
- **Preserved Materials**: `docs/decisions/materials/2026-12/20261226-feature-intent`
- Target Docs Blueprint: `PROP-feature-intent-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A person decides that `/orchestrate` hands off even a small fix and accepts the extra time and tokens. Weeks later an
agent wonders whether a preference for speed changes that, or edits the shared text so that it does. The person then
answers the same question again, or loses the choice without noticing.

- The decision exists, but not where the choice comes up. `uv run devkit docs choices --subject delegation --text`
  returns three capability rules. None states the accepted cost. It stands only in the consequences of
  `ADR-active-orchestrate-delegation`.
- `SPEC-human-decision-authority` settled who may change a commitment. No rule says that an agent proceeds on a settled
  trade-off without asking, or that an answer is kept so that the question does not return.
- `CAP-DOCS-document-model#direction-placement` already reserves `direction/intents/<area>/`, and `devkit docs choices`
  already reads records there. No instruction or template says what to write.

**Hypothesis.** If agents draft a short Intent record from decisions that a person has made, and act on it, then the
person settles a recurring trade-off once and confirms only what is new.

The first draft asked whether readers choose better with Intent than without it and kept Intent only if they did. That
measured the document instead of serving the milestone goal: agents "resolve recurring choices without asking again"
(`MS-human-decisions`). This version replaces that bar.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Record Intent for recurring feature trade-offs so that system capabilities are extended.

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

1. **Recording.** How does a decision that a person already made become a record with the least effort from them, and
   without an agent's inference passing as their decision?
2. **Acting.** With a record at hand, when does an agent proceed, and which few conditions make it ask?
3. **Keeping an answer.** When a new trade-off is settled, how is the answer recorded so that the same question does not
   return?

Dropped, because they only served to prove usefulness: the comparison of answers with and without Intent, and the
scoring against linked contracts. Kept as a check of the format: both delegation choices stay intact, the exception for
one trivial action does not grow, a missing or conflicting decision surfaces, and a syntax correction gets no record.

`MAT-feature-intent-check` holds the evidence: 13 fresh readers in three small rounds.

- Six readers acted on records. They met the key in all 28 answers. They asked only before changes that would remove a
  settled choice, for the disputed package preference and beyond the accepted cost.
- Four readers drafted records and kept answers with a first guide. No agent's guess entered a record as a human
  decision. The guide failed in other ways: decision drivers became priorities, the section on when to ask lost the
  reversal of the priority, one reader asked four needless questions, and one planned to repeat a one-off question
  every day.
- Three readers repeated those tasks with the corrected guide and none of these failures returned. One still asked a
  needless question, about a rule and its ADR that differ; `decision-writing` already answers it.
- The `challenger` review then changed the guide again: a lookup before asking, a decision that wins over its record,
  stricter sources and a record that every answer for later cases gets. No reader has used that wording.

Limits: one or two readers per packet, excerpts instead of the repository, and written answers instead of real runs. The
check shows that the format can be followed. It does not show how often people are asked in practice.

### 3. Proposed Design & Impact

`target-docs.md` holds the rule drafts, the `intent-writing` instruction and the template. `ADR-intent-records` holds the
decision and the rejected options.

#### 3.1 The record

An Intent record is an ID-free Markdown file at `direction/intents/<area>/<key>.md` of a docs root. It has `title` and
`summary`, one declaration that `devkit docs choices` reads, and five sections with fixed headings:

| Section | States |
| --- | --- |
| `Situation` | Who is affected and when, wide enough for later cases |
| `Priority` | Which goal comes first, the accepted cost, and its bound and bearer when a source states them |
| `Left open` | What agents choose without asking |
| `Ask first` | A fixed sentence on what needs the person, then likely examples |
| `Examples` | One ordinary and one boundary case, each with the governing rule ID |

The record states the priority where the choice comes up and follows the human decision it cites. If the two differ, the
decision wins and the agent corrects the record. The ADR keeps the reasons and rejected options, and each capability or
invariant document keeps its rules. The record copies none.

#### 3.2 From a decision to a record

1. An agent drafts the record from decisions of the responsible person: an ADR that a person accepted or that states
   their choice, or an explicit instruction.
2. Every statement names its source. An inference stays out of the record and goes to the caller.
3. A fully sourced record needs no confirmation. The agent quotes its priority in its report, so the person can correct
   it without being asked.
4. An agent asks only about content that no source supports, and only when the present work depends on it.

#### 3.3 Acting on a record

Before asking, an agent looks for a record with `devkit docs choices`. It applies the priority to every case within the
situation, including cases that no example shows. It asks when:

- the change would reverse the priority, pass the accepted cost or remove a protected choice, alone or together with
  earlier changes (`CAP-DOCS-documentation-ownership#protected-changes`);
- governing decisions conflict and none states which comes first (`CAP-DOCS-documentation-ownership#unresolved-authority`);
- no decision covers the choice and it goes beyond the agent's discretion (`CAP-DOCS-documentation-ownership#ordinary-choices`).

A missing source alone is no reason to stop. The agent follows the current rules, reports the gap and leaves the
commitment unchanged. It asks about the unresolved effect only and continues independent work.

#### 3.4 Keeping a new answer

Each option of a question names the cases it covers. One answer then settles both the choice and its scope. The agent
records the decision in an ADR or the work record before its task ends, also when the answer leads to no other change,
and the Intent record cites it. An answer without any scope covers the present task only. If the same choice comes
back, the agent asks once more and offers an option for all later cases.

#### 3.5 What a person decides and what an agent may choose

| Needs the person | The agent chooses |
| --- | --- |
| The order of the goals | Wording that keeps the meaning |
| The accepted cost and its bound | Examples and links |
| Which freedom is protected | The file key, area and split into records |
| Widening or narrowing the situation beyond the decision | Whether a record is worth writing |
| A change to any of these | Adding a sourced statement |

#### 3.6 Planning decisions

These follow from accepted decisions, the repository or a reversible default, so they are no questions to the user.

- **Carrier**: the reserved ID-free record. An indexed kind would be a new ID scheme, which the non-goals exclude.
- **No confirmation of sourced statements**: this follows the milestone goal and
  `CAP-DOCS-documentation-ownership#ordinary-choices`. It is reversible by one rule.
- **ADR accepted by policy**: no source for a record, because a gate policy shows no human choice. The choice stays in its
  ADR, where an agent can still revise it by the ordinary procedure.
- **SDD `session` task**: a record is a Living Spec change, so an answer for later cases raises the task to `spec` under
  the present workflow. This proposal does not change that; it names the effect to the sibling proposals.
- **Unscoped answer**: it covers the task only (`CAP-DOCS-documentation-ownership#temporary-exceptions`).
- **When no record is written**: one rule already gives the answer wherever the choice comes up, or no trade-off recurs.
- **No new check**: `devkit docs choices` reports a missing source in the declaration. A broken rule citation in the
  body stays unreported today; the feedback of this proposal records it.
- **Order with `PROP-invariant-documents`**: none. This proposal adds rules and one table row. It replaces no rule that
  the other proposal replaces, and a record cites whichever document owns the rule.

#### Non-goals

- No required Intent for each capability, package or task. No directory layout or document ID scheme.
- No adoption in devkit features, changes to delegation policy, workflow steps or context delivery.

### 4. Lifecycle & Retirement Criteria

- Revise a record in the change that revises its governing decision, together with its examples.
- Retire a record when its trade-off no longer comes up, or when one rule gives the answer wherever it does.
- Correct the format if agents ask again about a trade-off that a record settles, or if a record states something that no
  person or accepted decision settled.
- Remove the instruction and template if a different owner takes over these standing priorities.

