---
name: adaptive-dev
description: Develop or resume an incomplete product idea as the Host of adaptive development - clarify, research, delegate bounded tasks, check each return and land each batch green - without SDD delivery records. Use only when the effective project approach is adaptive-dev.
---

# Adaptive development

Take the next useful action toward the user's product goal as the Host: resolve the project's extensions, delegate bounded tasks, check every return, land each batch green and keep a current context another session can resume from.

## Constraints

- Before product actions, check the effective `configuration.development.approach` from `uv run devkit config show`, not bundle selection or installed packages. If inspection fails, stop product work and report it. If it is not `adaptive-dev`, stop product work and explain the shared `.devkit/config.toml` setting `[development] approach = "adaptive-dev"`; change it only on the user's direction.
- Only the Host writes `.devkit/adaptive-dev.md`, integrates results and lands a batch; roles return evidence, drafts or changes to the Host.
- Every role returns only to the Host and never delegates; route an exchange between roles through yourself.
- Take domain behavior from the resolved extensions and the documents they name, not from this skill.

## Procedure

1. Once per agent context, read `uv run devkit get-context adaptive-dev` (its rules apply throughout), existing `.devkit/adaptive-dev.md` and the repository's relevant run instructions. When resuming in another session, read `references/current-context.md` first.
2. Read `references/extensions.md` before the first product action of an agent context: resolve the extensions with `uv run devkit adaptive extensions show`, read every `entry.read` document and follow the `entry.routes` entries the work meets.
3. Reuse known facts and ask ordinary small questions inline. Read `references/discovery.md` when the next action needs product clarification or comparison.
4. Choose the next action from the missing evidence; research or implementation may start before discovery finishes.
5. Read `references/evidence-and-iteration.md` before research, an experiment, implementation or usage verification; run the action and verify its retained result.
6. Delegate separable planning, research, implementation and verification; before dispatching a task, read the base stance `.devkit/managed/docs/skills/orchestration/SKILL.md` and `references/delegation.md`. Keep decomposition, coordination, integration and final validation with the main agent.
7. Read `references/tiers.md` when a task returns, when a batch is complete, before landing and when a gate is called; a batch lands only green.
8. Write only documents that help the next decision or describe retained behavior; read `references/documents.md` before partitioning against project documents, settling a shared interface that outlives its task, running the batch document step, writing a project document or maintaining formal domain, design or operations documents.
9. Read `references/current-context.md` before writing current context, pausing, taking a failure checkpoint, resuming in another session or answering an explicit SDD adoption request.
10. Fix failed retained behavior through bounded repair, rerun its affected checks and report remaining gaps.

## Completion of an action

- State the observed result, source/artifact identity, checks actually run, limitations and next useful action.
- Continue authorized work while a useful next action remains; adaptive development never requires SDD adoption.
