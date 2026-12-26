---
id: ADR-orchestration-stance-as-docs-skill
title: Orchestrator stance as a model-invocable docs skill
summary: For every devkit-docs installation, we ship the orchestrator stance as a model-invocable docs:core skill that spec and adaptive-dev cite as their base, to keep it out of the root AGENTS.md and subagent context, accepting that it applies only once loaded.
proposal: SPEC-orchestration-guidance
status: accepted
created_at: 2026-12-08
---

# [ADR-orchestration-stance-as-docs-skill] Orchestrator stance as a model-invocable docs skill

Superseded in part by `ADR-essential-delegation-package`: the model-invocable `orchestration` skill in `docs:core`
and the clause that the skill is not named `orchestrate` to avoid the owner's personal `/orchestrate` skill; the stance
wording and the nested-agent scope remain, now in the stance document and the `orchestrate` skill. Its reach driver
(every devkit-docs installation finds the stance) is given up: the stance is a managed document only and
`orchestrate` is user-invoked, so a repository without `essential:skills` has no model-invocable stance.

Superseded in part by `ADR-adaptive-host-discretion`: the clause "Spec and adaptive-dev cite the skill as their base and keep only what their layer adds" for adaptive-dev only, whose Host follows the stance only where it agrees with this decision.

Superseded in part by `ADR-sdd-delegation-depth`: the retention of the SDD delegation depth limit in §4 only.

## 1. Context & Problem Statement

The owner's explicitly invoked `/orchestrate` skill holds a five-point orchestrator stance. Outside devkit it carried
most of the owner's work. devkit has no shared orchestrator stance: `spec-orchestrate` and the worker contracts state
parts of it inside Units only, and adaptive-dev states one line in an opt-in constitution. Many of the owner's
repositories install `docs` without `spec`, so neither reaches them (`MAT-orchestration-layer-map`).

The root `AGENTS.md` block is the only always-on channel, but every subagent reads it too. Any stance text there
multiplies its context cost across all agents, and only the orchestrating agent needs it. A skill's one-line
description is visible to the agent that chooses skills, and its body loads only when that agent or the user invokes
it.

## 2. Decision Drivers

- Reach: every installation that uses devkit-docs, with or without `spec` or `adaptive-dev`.
- Feel: aggressive parallel delegation, a lean main context and conclusions instead of dumps, as in `/orchestrate`.
- A light root `AGENTS.md`: no stance text that every agent and subagent carries.
- No dependency on spec concepts (Units, waves, envelopes).
- One owner for the stance, so stricter layers cite it instead of restating it.
- A subagent that loads the stance must not turn into an orchestrator its contract did not make it.

## 3. Considered Options

- Keep the current state: a stance only inside spec Units and opt-in adaptive-dev. This fails reach.
- Root `AGENTS.md` guidance fragments that carry the stance (the first Planning turn's design). They reach every turn,
  but every subagent pays their bytes and reads a stance meant for the orchestrator. The user rejected them.
- A root fragment that points to a docs instruction. It still adds a line every agent reads, and an instruction loads
  only through `get-context`. The user rejected it.
- An explicit-only skill, like the owner's `/orchestrate`. Other guidance may never suggest it, so spec and
  adaptive-dev could not cite it as their base, and large work would not load it unless the user asked.
- A model-invocable `docs:core` skill (selected).

## 4. Decision Outcome

Chosen option: a model-invocable `orchestration` skill in the `docs` bundle's `core` preset, because it reaches every
devkit-docs installation and loads only into the agent that orchestrates, while the root `AGENTS.md` gains no stance
text.

- The `docs:core` preset ships the `orchestration` skill with `auto` invocation: the agent loads it for large or
  multi-part work by its description, and the user may invoke it directly. →
  `CAP-DIST-essential-bundle#subagents-preset` (MUST)
- The skill states the stance in devkit's words, names no other skill and uses no spec concept. →
  `CAP-DIST-essential-bundle#orchestration-stance-wording` (MUST)
- An agent another agent started follows its assignment and contract: it delegates only where they allow it,
  orchestrates only when they make it split and dispatch work, and keeps their sequencing, scope, delegation and depth
  limits over the stance. An agent working with the user directly orchestrates.
  → `CAP-DIST-essential-bundle#orchestration-stance-scope` (MUST)
- Spec and adaptive-dev cite the skill as their base and keep only what their layer adds; spec cites it by its managed
  path, and its own sequencing, scope and delegation rules bind over the base. Every spec-layer addition, such as
  literal write scopes, snapshot pairs, the wave journal, the turn-end wait and the delegation depth limit, stays. →
  `CAP-HARN-agent-guidance#orchestration-stance-as-base` (MUST)
- The skill is not named `orchestrate`, so it does not collide with the owner's personal `/orchestrate` skill, which
  stays unchanged outside the repository.

## 5. Consequences

- Positive: every devkit-docs installation has the stance available, the root `AGENTS.md` and subagent contexts carry
  none of it, and the spec and adaptive-dev layers lose generic restatements.
- Negative: the stance applies only after the agent or the user loads the skill. On a small task the agent may not
  load it, which is intended.
- Neutral: the docs bundle has context sources, so sync would prefix the skill with the `devkit get-context docs`
  prerequisite; the skill sets the per-skill switch of `ADR-skill-context-prerequisite-switch` and loads without the
  docs context.
- Risk: a subagent loads the skill and fans out again. The scope section comes first and keys on an observable fact
  (another agent started you), and leaf contracts such as `implementer` keep their own no-delegation lines.
- Follow-up: when `SPEC-wave-verification-tiers` changes `spec-orchestrate` verification, it cites the skill rather
  than restating the stance.

## 6. Confirmation

The docs bundle integration tests under `packages/devkit-docs/tests/integration/bundles/docs/` check that `docs:core`
registers the skill with `auto` invocation and `context_prerequisite = false`, that its managed and projected copies
carry no context prerequisite, that its projections carry no native explicit-only setting, and that its
body holds the anchor phrases (the scope phrases included) and no other skill name or spec term. The spec bundle tests
check that the cited skills and contracts carry the managed-path citation and the precedence sentence, and that the
generic restatements of `MAT-orchestration-layer-map` §3 are absent. A review checks adaptive-dev's citation.
