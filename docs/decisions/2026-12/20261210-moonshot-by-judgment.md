---
id: ADR-moonshot-by-judgment
title: Moonshot by judgment in Planning
summary: Planning starts moonshot when the direction is open, by the runner's judgment or on the user's request, instead of on every first turn, and drops the divergence counter line.
proposal: SPEC-lighter-spec-pipeline
supersedes: [ADR-brief-only-moonshot-subagent]
status: accepted
created_at: 2026-12-10
---

# [ADR-moonshot-by-judgment] Moonshot by judgment in Planning

## 1. Context & Problem Statement

`ADR-brief-only-moonshot-subagent` makes Planning run `moonshot` by default on its first turn at `medium` and `high`
effort and records a counter line `divergences <n>, raised <m>, adopted <k>` in its material. The user often asks for
`moonshot` explicitly, and runs where the direction is already settled pay the call for nothing. No code, rule or
check reads the counter line (the former **Moonshot record** rule of `CAP-DLV-proposal-planning` was review only).

## 2. Decision Drivers

- Less fixed Planning cost where the direction is settled.
- Keep `moonshot` available, brief-only and never imitated.
- No record without a consumer.

## 3. Considered Options

1. Run by judgment: when the direction is open, on the runner's judgment or on the user's request; drop the counter.
2. Keep the default and drop only the counter line.
3. Keep both.

## 4. Decision Outcome

Option 1 (user).

Supersedes in part `ADR-brief-only-moonshot-subagent`: the default first-turn run at `medium` and
`high` effort and the counter line of the per-run material. The brief-only isolation, divergence routing, the rule
that a runner never writes `moonshot` designs itself and the per-run material stay.

## 5. Consequences

- Good: no fixed `moonshot` call or skip reason on turns whose direction is settled.
- Bad: a turn with an open direction that the runner misjudges as settled compares no brief-only alternative;
  `CAP-DLV-proposal-planning#minimal-and-target-options` still requires the runner's own minimal and target options
  when a direction axis is at stake.

## 6. Confirmation

`packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py` pins the new trigger wording.
