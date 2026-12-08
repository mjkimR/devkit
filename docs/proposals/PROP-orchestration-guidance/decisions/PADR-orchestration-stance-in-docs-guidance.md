---
id: PADR-orchestration-stance-in-docs-guidance
title: Orchestrator stance as docs guidance fragments
summary: For every devkit-docs installation, we ship the orchestrator stance as always-on docs:core guidance fragments that spec and adaptive-dev cite as their base, to make parallel delegation the default everywhere, accepting a 300-byte wording budget per fragment.
proposal: PROP-orchestration-guidance
# supersedes: [ADR-<slug>]   # write Supersedes in part `ADR-<slug>`: <the replaced clauses>. in Decision Outcome
status: draft
created_at: 2026-12-08
---

# [PADR-orchestration-stance-in-docs-guidance] Orchestrator stance as docs guidance fragments

## 1. Context & Problem Statement

The owner's explicitly invoked `/orchestrate` skill holds a five-point orchestrator stance. Outside devkit it carried
most of the owner's work. devkit has no always-on orchestrator stance. `spec-orchestrate` and the worker contracts
state parts of it inside Units only, and adaptive-dev states one line in an opt-in, on-demand constitution. Many of
the owner's repositories install `docs` without `spec`, so neither reaches them
(`MAT-orchestration-layer-map`). The only channel that is in context on every turn is a root `AGENTS.md` guidance
fragment, capped at 300 bytes of list items per fragment. An explicit-only skill may never be suggested by other
guidance, so the always-on form has to carry the stance itself.

## 2. Decision Drivers

- Reach: every installation that uses devkit-docs, with or without `spec` or `adaptive-dev`.
- Feel: aggressive parallel delegation, a lean main context and conclusions instead of dumps, as in `/orchestrate`.
- No pointer to an explicit-only skill, and no dependency on spec concepts (Units, waves, envelopes).
- One owner for the stance, so stricter layers cite it instead of restating it.
- Every-turn token cost and the 300-byte fragment cap.

## 3. Considered Options

- Keep the current state: a stance only inside spec Units and opt-in adaptive-dev. This fails reach.
- A stance section in the docs constitution: on demand, read only before document work. This fails reach for coding sessions.
- A spec or harness asset: never reaches docs-only installations. The user ruled it out.
- An always-on fragment that points to a new auto-invocable docs instruction holding the full stance. This reaches
  every installation, but adds a read step before the stance applies.
- Two always-on `docs:core` guidance fragments that carry the stance itself, within 300 bytes each (selected,
  pending `q1`).

## 4. Decision Outcome

Chosen option: two `docs:core` guidance fragments that carry the stance, because only the root `AGENTS.md` block
reaches every devkit-docs installation on every turn, and stating the stance there avoids both a skill pointer and an
extra read.

- The `docs:core` preset ships the orchestrator stance as guidance fragments in the root `AGENTS.md` block. → the
  **Orchestrator stance** draft for `CAP-DOCS-document-model` (planned) (MUST)
- The fragments state the stance in devkit's words, name no skill and use no spec concept (Unit, wave, envelope).
  → the **Orchestrator stance wording** draft for `CAP-DOCS-document-model` (planned) (MUST)
- The stance applies to the agent that received the user's task, and a subagent follows its own assignment instead.
  → the **Orchestrator stance scope** draft for `CAP-DOCS-document-model` (planned) (MUST)
- Spec and adaptive-dev cite the stance as their base and keep only what their layer adds. Every spec-layer addition, such as
  literal write scopes, snapshot pairs, the wave journal and the delegation depth limit, stays. → the **Orchestrator stance as base** draft for
  `CAP-HARN-agent-guidance` (planned) (MUST)
- The owner's personal `/orchestrate` skill outside the repository stays unchanged. Overlapping text in a session that
  has both is harmless.

## 5. Consequences

- Positive: every devkit-docs installation delegates and parallelizes by default, and the spec and adaptive-dev
  layers lose generic restatements.
- Negative: every root `AGENTS.md` grows by about 520 bytes, and the stance has to fit two 300-byte fragments.
- Risk: subagents read the root `AGENTS.md` too. The scope sentence keeps leaves from fanning out again.
- Risk: an always-on stance can push trivial lookups into subagents. `q2` settles whether the fragments state a limit.
- Follow-up: when `PROP-wave-verification-tiers` changes `spec-orchestrate` verification, it cites the base stance
  rather than restating it.

## 6. Confirmation

The docs bundle integration tests under `packages/devkit-docs/tests/integration/bundles/docs/` check the fragments'
presence, their 300-byte limit, their anchor phrases (the scope sentence included) and the absence of skill names and
spec terms. The spec bundle tests check that the cited skills and contracts carry the phrase "orchestrator stance". A review checks that spec and
adaptive-dev cite the base instead of restating it.
