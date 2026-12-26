---
id: SPEC-proposal-purpose
title: Keep each proposal's original purpose clear through delivery
summary: Make each proposal state on its own what should improve, for whom and why, so Planning, review and Development can judge their choices against that purpose, with or without a milestone.
status: planned
created: 2026-12-26
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-proposal-purpose] Keep each proposal's original purpose clear through delivery

## 1. Problem Statement & Motivation

Handed off from proposal PROP-proposal-purpose on 2026-12-26.
- **Preserved Materials**: `docs/decisions/materials/2026-12/20261226-proposal-purpose`
- Target Docs Blueprint: `PROP-proposal-purpose-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** A person who asks for a change should get the improvement they asked for, even when other agents plan,
review and build it without having seen the original conversation. The proposal alone must carry enough of the
intent for them to do that, with or without a milestone. It would miss the point if people had to approve or answer
more than before. Assumed: it would also miss the point if proposals stated a purpose and no later step compared the
work with it.

### 1. Background & Hypothesis

An agent that sees only the local problem optimizes for it. `PROP-feature-intent` belongs to a milestone whose goal is
that agents resolve recurring choices without asking people again. Its draft at `fe2f9e153` never states
that goal. It keeps an Intent record "only if readers make a better choice" than they could without one, and its spike
questions measure that. The draft had a full background section. The user noticed the drift during Planning.

Four gaps let a draft like that pass:

- **Authoring.** The scaffold prompts for "background, current challenges, and core hypothesis" and for "key
  uncertainties and technical questions"
  (`packages/devkit-development/src/devkit_spec/features/proposals/usecases/scaffold.py:353`). Only the optional
  `summary` asks why, in one or two sentences about the change. No prompt asks who should be better off. The annotated
  template in the bundle has the same prompts.
- **Review.** The `challenger` checks a change against the proposal's "stated drivers"
  (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`). No item asks whether
  the finished design would achieve the purpose, or whether the proposal states one.
- **Development.** Handoff carries the background into the spec, and `spec-specify` then rewrites it. Nothing asks for
  the purpose to survive that rewrite. `spec-review` checks acceptance criteria and plan commitments, so a result that
  passes every criterion and still misses the purpose has no step that would find it.
- **Milestone guidance.** Planning never judges an option against a milestone's goal
  (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/backlog.md.jinja:96`).
  `SPEC-milestone-non-binding` added this because agents treated rough milestone wording as requirements. The guidance
  names no use for the goal, not even noticing that a proposal points another way.

The gaps are visible in the sources. That they caused the drift is an inference from one case. A sample of 16 delivered
proposals (`MAT-purpose-statement-sample`) shows the authoring gap is common: 4 openings say both who benefits and what
improves for them, 7 say only what improves and 5 say neither. One of the 5 only points to its milestone.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Keep each proposal's original purpose clear through delivery so that system capabilities are extended.

## 3. Non-Goals

- **Scope Excluded**: a new approval gate, a mandatory milestone or an automatic check of whether a purpose is good.
- **Scope Excluded**: rewriting existing proposals and completed specs.
- **Scope Excluded**: a purpose paragraph for specs and sessions without a proposal.
- **Scope Excluded**: Adaptive workspaces and the neutral request template, which already asks for a rationale.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] A new proposal asks for its purpose first
- **Given** a workspace with `devkit-development`
- **When** `devkit spec proposal new <slug>` runs
- **Then** the body has the `**Purpose.**` label with its prompt between the H1 and the first H2, and the annotated
  template has the same body prompts

### [AC-02] The purpose opens the handed-off spec
- **Given** an accepted proposal with a purpose paragraph
- **When** handoff creates the spec
- **Then** the paragraph is the first carried text of the problem statement, and `spec-specify` directs the author to
  keep its meaning there

### [AC-03] Planning cannot change the purpose silently
- **Given** Planning evidence that calls for a different purpose
- **When** an agent follows the Planning reference
- **Then** it keeps the current purpose and puts the old one, the new one and the reason to the user in the question
  round

### [AC-04] Reviews compare the work with the purpose
- **Given** the `challenger` role file, the `necessity` lens and `spec-review` Step 2
- **When** a reviewer follows them
- **Then** the `challenger` judges the proposal and the final reviewer judges the result against the stated purpose

### [AC-05] A milestone stays optional and non-binding
- **Given** the Backlog guidance on milestones
- **When** an agent authors or reviews a proposal
- **Then** the milestone's goal serves only to notice a conflicting direction, and no design option is judged against
  its goal, exit condition or non-goals

### [AC-06] The new check notices the drift that motivated it
- **Given** the `PROP-feature-intent` draft at `fe2f9e153`, with a purpose paragraph written from its request, and the
  changed `challenger` role file
- **When** one fresh `challenger` reviews it without being told the expected finding
- **Then** it reports that the spike questions and the condition for keeping the format measure something other than the
  purpose, or the wording of item 7 is revised and the replay repeated. The result is recorded with the spec, and no
  permanent test is added

### [AC-07] An acceptance shows what it confirms
- **Given** a proposal whose purpose is missing or has an `Assumed:` mark
- **When** the Host presents it for acceptance, after Planning or directly
- **Then** the request shows a purpose with its marks, and only a user's acceptance confirms them

### [AC-08] No new approval
- **Given** the changed guidance
- **When** a user creates, plans and hands off a proposal whose purpose does not change
- **Then** the workflow has the same gates as before, and showing the purpose waits for no reply

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

All three are settled. The evidence is in `MAT-purpose-statement-sample`.

- **Q1. What is the least a proposal must state?** Who should be better off, what improves for them and what result
  would miss the point. "Why now" is dropped: `priority` and the background already hold it.
- **Q2. Where does the purpose live so that it survives handoff?** In a paragraph before the first H2. Handoff already
  carries text there to the start of the spec's problem statement, so no handoff code changes.
- **Q3. How does a reader tell the requester's purpose from an agent's reading of it?** Whatever the requester did not
  say or confirm is marked `Assumed:`. Unmarked text is the requester's.

### 3. Proposed Design & Impact

#### State it

Every new proposal opens with a labelled paragraph between its H1 and section 1. The scaffold writes the label and the
prompt, and the annotated template has the same prompt. A filled example:

> **Purpose.** People who maintain several repositories should be able to update them all without checking each one by
> hand, because a missed failure today surfaces days later. An update command that is faster but still needs a manual
> check of every repository would miss the point. Assumed: a failed repository may stay on its old version until the
> next run.

- The prompt asks for two to four plain sentences: who should be better off, what improves for them, and what result
  would follow the text below and still miss the point. It asks to leave the solution out unless the requester asked
  for that solution.
- The prompt of section 1 asks what goes wrong today, with evidence. It asks for a hypothesis only where the outcome is
  uncertain. The prompt of section 2 asks only for questions whose answers can change the design. Headings stay as
  they are.
- The author writes the purpose from the request before the rest of the draft. An adopted neutral request supplies it
  from its Request and Rationale. A child of a split states the part of its parent's improvement that it delivers by
  itself.
- The reply that reports the new draft to the user shows the purpose. The author then still has the conversation, and
  the user can correct one paragraph instead of a finished design. The author asks for no confirmation and does not
  wait.

#### Keep it

- Planning may rewrite the hypothesis, the questions and the design freely. It may reword the purpose without changing
  its meaning.
- If the evidence calls for a different purpose, Planning keeps the current one and asks the user in the turn's
  question round. The question shows the old and the new purpose with the reason. A changed goal is already the user's
  decision there, so this adds no gate.
- If a proposal has no purpose, the first Planning turn writes one from the proposal and the task request, with
  `Assumed:` where it infers. It asks the user only if two readings would lead to different designs.
- A direct acceptance has no Planning turn. There the Host writes a missing purpose the same way before it presents the
  acceptance, so no proposal reaches Development without one.
- The acceptance request, after Planning or direct, shows the purpose with its `Assumed:` marks. Acceptance by the user
  confirms the marks shown there. Acceptance by policy confirms none, so the marks stay.

#### Check it

- **Planning, at every effort.** Before the turn ends, the runner compares the finished proposal with its purpose. This
  covers `low`, where no `challenger` runs.
- **`challenger`, new item 7.** If everything were delivered as written, would the people named in the purpose get the
  stated improvement? Spike questions, acceptance checks and retirement conditions that measure something else are the
  sign to look for. A proposal without a purpose is a finding. The `necessity` lens owns the item.
- **`spec-review`, Step 2.** The reviewer compares the delivered result as a whole with the purpose paragraph the spec
  carries. A result that passes every criterion and misses the purpose is a `P2`. As with an omission whose purpose is
  unmet, the implementer's own reason cannot waive it. `review-loop.md` section 3 owns that level and gains the case.

A fresh reviewer judges the work against the written purpose. It cannot see that the purpose itself was written wrong.
Showing the paragraph to the user at the start is what covers that case.

#### Carry it

`spec-specify` keeps the paragraph at the start of the spec's problem statement when it rewrites the carried text, for
features and bugfixes. It keeps the meaning and any `Assumed:` mark the user has not confirmed.

#### Milestones support this and are never required

If a proposal belongs to a milestone, its author and the `challenger` read the milestone's goal to notice a purpose that
points another way. They correct the proposal when the request settles the conflict, and otherwise ask the user. The
purpose still stands on its own without a pointer to the milestone. A milestone's goal, exit condition, non-goals and
wording still constrain no design option, so the protection from `SPEC-milestone-non-binding` stays.

#### Files

| File | Change |
| --- | --- |
| `features/proposals/usecases/scaffold.py`, `templates/proposal.md` | The purpose label and prompt, and the narrower prompts of sections 1 and 2 |
| `skills/spec/references/proposals-catalog.md` | Writing the purpose first and showing it in the reply |
| `skills/spec/references/planning.md` | Missing purpose, purpose change and the comparison before the turn ends |
| `skills/spec/references/backlog.md.jinja` | The use of a milestone's goal, and the purpose in a direct acceptance |
| `skills/spec-review-proposal/SKILL.md` | The purpose with its marks in the acceptance request |
| `roles/challenger.md`, `skills/spec/references/lens-fan-out.md` | Item 7 and its lens |
| `skills/spec/references/review-loop.md` | The `P2` case for a result that misses the purpose, and who can dispose of it |
| `skills/spec-specify/SKILL.md`, `skills/spec-review/SKILL.md` | Keeping the paragraph and comparing the result with it |
| `docs/work/proposals/README.md` | The purpose beside the hypothesis and spike questions |

`features/proposals/services/body.py` stays as it is. A test fixes that a purpose paragraph lands first in the carried
problem statement. Another fixes that the scaffold and the template give the same body prompts.

#### Planning decisions

- **A paragraph before section 1, not a `## Purpose` section.** A new section would need a new row in the carrying table
  of `CAP-DLV-proposal-handoff` §4.2, because its heading matches none and would land in the carried notes. A paragraph
  inside the background section would be carried, but the reader would meet it under a heading about the problem.
- **Two copies of the prompts, held together by a test.** Generating one from the other would tie the scaffold to an
  installed bundle for a few lines of text.
- **No automatic check for a missing purpose.** Existing drafts have none, and a check could not tell a real purpose
  from filler. The `challenger` reports it.
- **No `moonshot` run.** The user settled the direction, and the change adds prompts to existing steps.
- **No PADR.** Every choice here can be reversed by editing guidance.

#### Relation to the sibling proposals

`PROP-decision-context` selects the decisions an assignment needs, and `PROP-decision-review` compares results with
decisions already made. This proposal supplies the purpose of the work itself, at one fixed place in the proposal and the
spec. A purpose that the user accepted is a human decision they can use. One marked `Assumed:` is not.

All three change the same bundle, and so does the accepted `PROP-invariant-documents`. Their Development runs in
sequence, in the order the Host holds: the proposals of `MS-human-decisions` before `PROP-invariant-documents`.

### 4. Lifecycle & Retirement Criteria

Review the prompts after the proposals of `MS-human-decisions` are delivered. Shorten or remove a prompt whose answers
only restate the title or summary. If the user still has to correct a proposal's direction during Planning, find which
step had the purpose in front of it and missed the conflict before adding text.

