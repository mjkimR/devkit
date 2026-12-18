---
id: PROP-adaptive-goal-pursuit
title: Pursue ambiguous goals through verified outcomes
summary: "Turn an ambitious request into observable success criteria, pursue the outcome autonomously and report any shortfall against the original goal."
status: reviewing
created_at: 2026-12-18
target_area: capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-adaptive-development-overhaul
boundaries:
  owns:
    - packages/devkit-adaptive/
    - docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    - docs/usecases/delivery/UC-advance-an-idea.md
  excludes:
    - packages/devkit-spec/
    - packages/devkit-dist/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-adaptive-goal-pursuit] Pursue ambiguous goals through verified outcomes

## 1. Background & Hypothesis

A user asks to make a large repository much easier to navigate. Finishing a search prototype tells the
user little about whether someone can now find the right code. The unit of success in
`UC-advance-an-idea` is a useful action in one sitting
(`docs/usecases/delivery/UC-advance-an-idea.md:26–27`). Adaptive development already permits broad
iteration within a stable goal and requires direction when that goal changes
(`docs/capabilities/delivery/CAP-DLV-adaptive-development.md:98–101`).

We expect the Host can take responsibility for the entire requested outcome if it keeps the original
intent, a representative test and the next unresolved decision in view across actions and interruptions.

## 2. Technical Spike Questions

- Can the existing entry scale from a precise fix to open-ended pursuit, or does a separate explicit
  skill make the expected effort clearer? Compare both on the same small and ambiguous requests.
- How can a qualitative goal be tested when no baseline exists? Try a reproducible usage scenario
  and check whether a misleading proxy could improve while actual usage gets worse.
- Which unresolved decisions need to survive a pause so a fresh Host can proceed without repeating
  the interview or committing to a stale plan?

## 3. Proposed Design & Impact

1. Recover the intended outcome, constraints, authority and resource limits from the request and
   project. Interview only for consequential gaps the user must settle. A clear small request can
   proceed directly to its existing check.
2. Establish a representative before-and-after comparison where possible. For navigation, replay real
   lookup tasks and check correctness alongside elapsed time. Label inferred measures as provisional.
3. Track which open questions depend on earlier answers. Resolve available facts independently, make
   reversible choices within authority and revisit affected decisions when evidence changes. Ask
   before changing the goal, relaxing a constraint or exceeding authority. Continue independent work.
4. Keep going while a useful authorized step remains. Preserve the best verified result and enough
   current evidence to resume. If a measure changes, explain why and retain the original comparison.
   Report the remaining gap and the evidence for any limit. Exhausting a budget proves no impossibility.

Scope excludes approach selection, experiment procedures, parallel team structure and a permanent decision log.

## 4. Lifecycle & Retirement Criteria

Demonstrate a vague request through delivery and a resumed run where the first approach fails.
A faster lookup that returns the wrong file must fail. If a tenfold target yields only a fourfold
improvement within budget, reproduce the gain and report the target as unmet. Verify a routine fix
requires no interview or new records. Retain this guidance only if it improves follow-through without
expanding the Host's authority.
