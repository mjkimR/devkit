---
id: ADR-leads-on-request
title: One lead per independent task on request
summary: "For users with several independent tasks, we let orchestrate and adaptive-dev run one lead per task when asked, to keep each task's inner steps out of the main context, accepting more subagents and one more handoff."
status: accepted
created_at: 2026-12-24
proposal: SPEC-with-lead-delegation
supersedes: [ADR-adaptive-kernel-recast, ADR-adaptive-trial-selection]
---

# [ADR-leads-on-request] One lead per independent task on request

Superseded in part by `ADR-lead-shared-worktree`: the clause "An adaptive lead runs its writers one at a time, because it owns one worktree" only.

Superseded in part by `ADR-adaptive-host-discretion`: the adaptive clauses on a lead's single boundary record, the Host's retained review, serial writers, the three-tier limit and independent comparison, and the fallback to direct assignment with a notice, for adaptive development only; leads on request and every `orchestrate` clause remain in force.

Superseded in part by `ADR-orchestrate-fewer-limits`: the clause "Three tiers are the limit" as a fixed limit only; a tighter workflow limit still wins.

## 1. Context & Problem Statement

The main agent can run independent tasks together, but it briefs and collects every investigation, edit and check of
each task itself. With several tasks its context fills with their inner steps. `orchestrate` allows a `role-worker` to
delegate further without saying when. `ADR-adaptive-kernel-recast` forbids it for `adaptive-dev`, because no consumer
used the earlier role leads. `ADR-adaptive-trial-selection` coordinates trials directly, because a lead per trial
needed new authority.

## 2. Decision Drivers

- Several independent tasks run at the same time without filling the main agent's context.
- The user decides when the extra tier is worth its cost.
- One definition of a lead for both skills.
- The Host keeps ownership of boundaries, review and integration.
- No syntax or depth setting to learn.

## 3. Considered Options

- **Leads on request in plain words** (selected): predictable and shared by both skills, but the user has to ask.
- **Keep two tiers**: simplest, but the main agent carries the inner steps of every task.
- **Let the main agent decide when to use leads**: nothing to ask for, but small tasks can gain a needless tier.
- **A depth number or mode**: finer control, but it invites tiers no task needs, and `orchestrate` has no modes
  (`ADR-active-orchestrate-delegation`).

## 4. Decision Outcome

We adopt leads on request, because the user controls the cost and both skills share one meaning.

- When the user asks for leads, as in `with lead`, each independent task gets one lead and the leads run together. →
  `CAP-DIST-essential-bundle#leads-on-request` (MUST), `CAP-DLV-adaptive-development#leads-on-request` (MUST)
- Three tiers are the limit, and a tighter workflow limit wins. → `CAP-DIST-essential-bundle#lead-depth` (MUST)
- Work that a lead cannot usefully split, or a host that cannot nest subagents, gets direct assignment with a notice. →
  `CAP-DIST-essential-bundle#lead-fallback` (MUST)
- `adaptive-dev` gains a sixth kernel role, `lead`. → `CAP-DLV-adaptive-development#kernel-selection` (MUST)
- Its role file joins the five kernel overlays at their location under `adaptive/roles/`. →
  `CAP-DIST-agent-projections#bundle-role-files` (MUST)
- The Host records a lead that writes and its subagents as one boundary and keeps review and integration.
- A competing trial can have its own lead on request. The Host still sets the common inputs, and independent
  comparison still precedes selection.
- An adaptive lead runs its writers one at a time, because it owns one worktree.

Supersedes in part `ADR-adaptive-kernel-recast`: the clause "Roles never delegate, never address one another and return only to the Host; no role lead, parent chain or child budget exists" for a lead the user asks for and its subagents only.

Supersedes in part `ADR-adaptive-trial-selection`: the clause "The Host coordinates bounded trials directly because local follow-ups fit the assigned scope" for leads the user asks for only.

## 5. Consequences

- **Positive**: The main agent receives one result per task, and behavior without the request stays the same.
- **Negative / Risks**: Leads use more subagents and tokens, and each handoff can drop detail. A domain bundle that
  already defines a role `lead` fails with `ADAPTIVE_EXTENSION_CONFLICT` until it renames the role.
- **Follow-ups**: Adaptive trials with overlapping write scopes still run in sequence. Reconsider that when it slows
  real work.

## 6. Confirmation

`bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py` and
`packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py` check the guidance. Review only: whether an
agent follows it.
