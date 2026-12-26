---
id: SPEC-proposal-purpose
title: Keep each proposal's original purpose clear through delivery
summary: Make each proposal state on its own what should improve, for whom and why, so Planning, review and Development can judge their choices against that purpose, with or without a milestone.
status: in-progress
created: 2026-12-26
related_capabilities:
  - CAP-DLV-proposal-authoring
  - CAP-DLV-proposal-planning
  - CAP-DLV-proposal-handoff
  - CAP-DLV-delivery-roles
  - CAP-DLV-delivery-workflows
  - CAP-DLV-backlog-and-milestones
related_usecases:
  - UC-plan-and-hand-off-a-proposal
workflow: sdd-spec-feature
---

# [SPEC-proposal-purpose] Keep each proposal's original purpose clear through delivery

## 1. Problem Statement & Motivation

**Purpose.** A person who asks for a change should get the improvement they asked for, even when other agents plan,
review and build it without having seen the original conversation. The proposal alone must carry enough of the
intent for them to do that, with or without a milestone. It would miss the point if people had to approve or answer
more than before. Assumed: it would also miss the point if proposals stated a purpose and no later step compared the
work with it.

### Background

Handed off from proposal PROP-proposal-purpose on 2026-12-26.
- **Preserved Materials**: `docs/decisions/materials/2026-12/20261226-proposal-purpose`
- Target Docs Blueprint: `PROP-proposal-purpose-target` (Living Spec targets for this plan and reconcile.md)

An agent that sees only the local problem optimizes for it. `PROP-feature-intent` belongs to a milestone whose goal is
that agents resolve recurring choices without asking people again. Its draft at `fe2f9e153` never states
that goal. It keeps an Intent record "only if readers make a better choice" than they could without one, and its spike
questions measure that. The draft had a full background section. The user noticed the drift during Planning.

Four gaps let a draft like that pass (sources as of the handoff, `ffcd2f128`):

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

- **US-1**: As a person who asks for a change, I want the proposal to say what should improve, for whom and what would
  miss the point, so that agents who never saw our conversation still build what I asked for.
- **US-2**: As an agent that plans, reviews or builds from a proposal, I want that purpose at one fixed place, so that I
  can judge the whole work against it instead of optimizing the part in front of me.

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
