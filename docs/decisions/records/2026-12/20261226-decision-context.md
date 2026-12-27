---
id: ADR-decision-context
title: Carry settled decisions in briefs and keep each lasting answer once
summary: For delegated and session work, we put the purpose and applicable settled decisions into SDD briefs, recommend it for Adaptive work and let a session record a lasting answer, to spare people repeated questions, accepting longer briefs and an ADR without a spec Unit.
proposal: SPEC-decision-context
supersedes: [ADR-blueprint-held-direction, ADR-delivery-classification]
status: accepted
created_at: 2026-12-26
---

# [ADR-decision-context] Carry settled decisions in briefs and keep each lasting answer once

Superseded in part by `ADR-project-steering-reading`: the recommendation in §4 on Adaptive discovery only for reading active project Steering before setting direction.

Superseded in part by `ADR-direct-scout-discovery`: the requirement in §4 to complete decision lookup and supply its results before briefing a Scout solely to find that evidence.

Superseded in part by `ADR-intent-decision-source`: the §4 recording and session clauses only where they pair every lasting answer with an ADR or PADR.

## 1. Context & Problem Statement

`ADR-intent-records` settled that agents act on a settled trade-off without asking again and keep an answer for later
cases. Its instruction reaches only an agent that loads the docs context. A delegate knows what its brief says, and
briefs carry settled decisions only for one role and never the purpose of the work. An agent without them optimizes
its part or asks what the person has already decided. An answer given in a `session` task needs a decision record, which
`ADR-blueprint-held-direction` clause 3 allows only at `spec` depth. That price invites agents to skip the record.

## 2. Decision Drivers

- People are asked as little as possible, and never twice for the same choice.
- A delegate can serve the purpose without the Host's conversation.
- Context stays bounded: a delegate gets what can change its assignment.
- A record states only what a person decided, and no current rule changes without the checks of `spec` depth.
- One owner per statement and nothing new to operate.
- The Adaptive Host keeps its freedom to organize the work (`ADR-adaptive-host-discretion`), and explicit `/orchestrate`
  keeps its active handoff (`ADR-active-orchestrate-delegation`).

## 3. Considered Options

Delivery of decisions:

- **Links to the docs instruction from each role**: the smallest change, but every leaf then loads the docs context and
  searches for itself, and the purpose stays with the Host.
- **Purpose and applicable decisions in the brief, from one shared method** (selected): the caller selects once and each
  delegate reads a few lines, but a wrong selection reaches every delegate.
- **A command that assembles a brief from the declarations**: repeatable, but few choices are declared, and what bears on
  an assignment is a judgment. It can be added later on top of the selected option.

Force in adaptive development:

- **The same duties as in SDD**: one text for both, but a Host that briefs in one line would break a rule although the
  result is right. `ADR-adaptive-host-discretion` admits a fixed limit only for a sure loss, and a missed decision is a
  possible one.
- **Recommendations** (selected): the freedom stays, but an Adaptive delegate can miss a decision that its Host left out.
- **SDD only**: the least text, but Adaptive work gets no help with the same problem.

A lasting answer in a `session` task:

- **Raise to `spec` as today**: full checks, but a Unit with a specification, a plan, tasks and a reconcile for one sentence.
- **Defer the record to a later Unit**: cheap now, but the answer can get lost, against
  `CAP-DOCS-documentation-ownership#kept-answer`.
- **Record it in the session, limited to an ADR and an Intent record** (selected): the person who decided is present and
  sees the recorded priority, but no independent reconcile reads it.

## 4. Decision Outcome

We put the purpose and the applicable settled decisions into the briefs of SDD, recommend the same in adaptive
development and keep a lasting answer where it is given, because this spares people repeated questions at the least added
context.

Supersedes in part `ADR-blueprint-held-direction`: clause 3, so far as it raises a session that only records a lasting answer.

Supersedes in part `ADR-delivery-classification`: the raise of a reclassified session to `spec` for a lasting design record or a Living Spec change, so far as the session only records a lasting answer.

- In SDD the Host looks for the purpose and the settled decisions before it briefs a role. →
  `CAP-HARN-agent-guidance#decisions-before-choices` (MUST)
- An SDD brief carries the purpose and only those decisions that could change the assignment. →
  `CAP-HARN-agent-guidance#purpose-and-decisions-in-a-brief` (MUST)
- In SDD a delegate acts on the decisions in its brief as the user's decisions. → `CAP-HARN-agent-guidance#acting-on-a-brief` (MUST)
- In SDD a delegate returns a question only for a changed commitment, a conflict or an open choice beyond its discretion.
  → `CAP-HARN-agent-guidance#questions-from-a-delegate` (MUST)
- In SDD the Host answers a returned question from a settled decision where one covers it. →
  `CAP-HARN-agent-guidance#answers-from-settled-decisions` (MUST)
- A direction tradeoff that a settled decision ranks is closed by the Host with that decision. It was no open question, so
  `ADR-bidirectional-planning-criticism` stands. → `CAP-DLV-proposal-planning#direction-tradeoff-question` (MUST)
- In adaptive development, looking for settled decisions, briefing with them and acting on such a brief are
  recommendations and add no fixed limit. The user's goal, constraints and decisions and truthful reports bind there as
  before. → `CAP-HARN-agent-guidance#recommended-in-adaptive-development` (SHOULD)
- Under explicit `/orchestrate` its own rules on splitting and handoff stay in force. →
  `CAP-HARN-agent-guidance#explicit-orchestration-unchanged` (MUST)
- In a proposal or spec Unit one run records a lasting answer: the run that folds it. →
  `CAP-DLV-delivery-workflows#one-recorder-for-a-lasting-answer` (MUST)
- A session may add the ADR and the Intent record of a lasting answer. An answer that supersedes an ADR or changes a
  current rule raises the session to `spec`. → `CAP-DLV-delivery-workflows#a-session-has-no-unit-and-no-artifacts` (MAY)
- An SDD brief stands alone, and isolation is not assumed where a check depends on it. In either approach a report calls no
  check blind if another input bears on its result. → `CAP-HARN-agent-guidance#no-assumed-isolation` (MUST)

## 5. Consequences

- **Positive**: Delegates of both approaches act on the same decisions as the Host. People answer a recurring question
  once, and keeping the answer costs one commit.
- **Negative / Risks**: An Adaptive Host may leave a decision out of a brief. Briefs grow by a few lines. A Host can miss a decision that nobody declared. The delegate's
  source names and the remark about a missed purpose are the safeguards. A session can record an answer
  wrongly; the quoted priority in the report lets the person correct it.
- **Follow-up**: If briefs repeatedly miss a declared decision, reconsider a command that assembles them.

## 6. Confirmation

Bundle tests check that the reference ships, that the common constitution, the payload reference and the Adaptive
delegation reference name it, that the Adaptive text states recommendations and adds no limit, and that both statements of the session exception agree. Review only: whether a brief
holds the right decisions and whether an agent asks needlessly.
