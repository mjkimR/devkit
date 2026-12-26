---
id: PROP-proposal-purpose
title: Keep each proposal's original purpose clear through delivery
summary: "Make each proposal state on its own what should improve, for whom and why, so Planning, review and Development can judge their choices against that purpose, with or without a milestone."
status: reviewing
created_at: 2026-12-26
target_area: behavior/capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-human-decisions
boundaries:
  owns:
    - behavior/capabilities/delivery/
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
    - packages/devkit-development/src/devkit_spec/features/proposals/
    - packages/devkit-development/tests/
  excludes:
    - packages/devkit-docs/
    - bundles/devkit-essential/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-proposal-purpose] Keep each proposal's original purpose clear through delivery

## 1. Background & Hypothesis

**Purpose.** A person who asks for a change should get the improvement they asked for, even when other agents plan,
review and build it without having seen the original conversation. The proposal alone must carry enough of the
intent for them to do that. Many proposals have no milestone, so none may depend on one for its purpose.

**What goes wrong.** An agent that sees only the local problem optimizes for it. `PROP-feature-intent` was requested
so that people settle a recurring trade-off once and agents stop asking again. Its first draft (commit `fe2f9e153`)
set out to show that readers choose better with an Intent record than without one, and made that the condition for
keeping the format. The draft had a full background section. The user noticed the drift during Planning.

Three gaps let a draft like that pass:

- **Authoring.** The scaffold asks for "background, current challenges, and core hypothesis" and then for
  "uncertainties and technical questions"
  (`packages/devkit-development/src/devkit_spec/features/proposals/usecases/scaffold.py:353`). It never asks what
  should improve or for whom. The annotated template in the bundle has the same prompts.
- **Review.** The `challenger` checks proportionality, alternatives, failures, contracts, claims and hidden decisions
  (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`). No item asks
  whether the finished design would achieve the purpose.
- **Milestone guidance.** Planning may not judge options against a milestone's goal
  (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/backlog.md.jinja:96`).
  `SPEC-milestone-non-binding` added this because agents treated rough milestone wording as requirements.

That these gaps caused the drift is an inference from one case. The gaps themselves are visible in the sources.

## 2. Technical Spike Questions

- **Q1**: What is the least a proposal must state for an agent without the conversation to continue in the intended
  direction? Start from the outcome, who benefits, why it matters now and what would miss the point. Drop any item
  that existing proposals show to be filler.
- **Q2**: Where does the purpose live so that it survives handoff? A `Purpose` heading matches no row of the carrying
  table in `CAP-DLV-proposal-handoff` §4.2 and would land in the carried notes. Compare a new row with a lead
  paragraph in the background section, which the handoff already carries into the problem statement.
- **Q3**: How does a reader tell the requester's purpose from an agent's interpretation of it, without quoting the
  conversation in the record?

## 3. Proposed Design & Impact

- **State it.** The proposal opens with its purpose in a few plain sentences, before the problem and the solution.
  A hypothesis and spike questions follow only where something is uncertain. They serve the purpose and never
  replace it. The scaffold and the annotated template give the same prompts.
- **Keep it.** Planning may rewrite the hypothesis, questions and design freely. If the evidence calls for a different
  purpose, Planning shows the old and the new one with the reason when it asks for `plan-accept`. An agent never
  changes the purpose silently to fit the design.
- **Check it.** The `challenger` asks whether the purpose would be achieved if everything in the proposal were
  delivered as written. It reports a mismatch as a finding. The same question applies when Development reports its
  result.
- **Carry it.** The spec states the purpose where Development and its reviewers read first.

**Milestones support this and are never required.** If a proposal belongs to one, its author and reviewer read the
milestone's goal to notice a conflicting direction. They resolve a conflict by correcting the proposal or by showing
it to the user. The exit condition, non-goals and wording of a milestone still constrain no design option, so the
protection from `SPEC-milestone-non-binding` stays.

`PROP-decision-context` selects the decisions an assignment needs, and `PROP-decision-review` compares results with
decisions already made. This proposal supplies the purpose of the work itself. All three change the same bundle, so
their Development runs in sequence.

### Non-goals

- **Scope Excluded**: a new approval gate, a mandatory milestone or an automatic check of whether a purpose is good.
- **Scope Excluded**: rewriting existing proposals and completed specs.
- **Scope Excluded**: Adaptive workspaces and the neutral request template, which already asks for a rationale.

## 4. Lifecycle & Retirement Criteria

Review the prompts after the proposals of `MS-human-decisions` are delivered. Shorten or remove a prompt whose answers
only restate the title or summary.
