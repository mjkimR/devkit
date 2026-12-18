---
name: adaptive-dev
description: Guides the Host in developing or resuming a product without SDD delivery records. Use only when the effective approach is adaptive-dev, including for incomplete ideas, fixes and usage verification.
---

# Adaptive development

## Constraints

- Before product actions, check the effective `configuration.development.approach` with `uv run devkit config show`.
  Installed packages and bundle selection do not determine the approach.
  If inspection fails, stop product work and report the failure.
  If it is not `adaptive-dev`, stop product work and explain the shared `.devkit/config.toml` setting
  `[development] approach = "adaptive-dev"`. Change it only at the user's direction.
- Keep decomposition, coordination, integration and final validation with the Host. Only the Host writes `.devkit/adaptive-dev.md` and lands a batch.
- Every role returns only to the Host and never delegates. Collect evidence, drafts and changes and relay any required exchange yourself.
- Follow the resolved extensions and their documents for domain behavior.

## Procedure

1. Read [`references/current-context.md`](references/current-context.md) first when resuming in another session.
   Once per agent context, read and apply `uv run devkit get-context adaptive-dev`, read `.devkit/adaptive-dev.md` if present and check the repository's run instructions.
2. Read [`references/extensions.md`](references/extensions.md) before the first product action in each agent context.
   Run `uv run devkit adaptive extensions show`, read every `entry.read` document and follow matching `entry.routes`.
3. Identify what the user asked you to finish. For a specific action such as correcting one example, finish with its usual checks, without a setup interview or extra record.
   For a delegated outcome, use the representative check in `references/evidence-and-iteration.md` to choose the next action.
   Read [`references/discovery.md`](references/discovery.md) when the next action needs clarification or comparison,
   or before adding a capability, setting or API even when the request is clear.
4. Choose the next action from the missing evidence. Research or implementation can start before discovery ends.
5. Read [`references/batch-sequence.md`](references/batch-sequence.md) when the goal looks too large for one batch to integrate and review well or when resuming a sequence.
6. Read [`references/documents.md`](references/documents.md) before partitioning a multi-writer build or other work governed by project documents, settling a shared interface that outlives its task,
   running the batch document step, writing a project document or maintaining formal domain, design or operations documents.
   Write only documents that help the next decision or describe retained behavior.
7. For separable planning, research, implementation and verification, read [`references/delegation.md`](references/delegation.md) before choosing the context.
   Read [`references/competing-trials.md`](references/competing-trials.md) before comparing competing approaches.
   As Host, delegate separable work under its rules. Read `.devkit/managed/essential/orchestration.md` before dispatching a task.
8. Read [`references/evidence-and-iteration.md`](references/evidence-and-iteration.md) before research, experimentation, implementation, usage verification or repair.
   Run the action and verify its retained result.
9. Read [`references/tiers.md`](references/tiers.md) when a task returns, a batch is complete or a gate is called, and before landing.
   A batch lands only green except for a user-authorized failure reproduced on the batch base.
10. Read `references/current-context.md` before updating current context, pausing, taking a failure checkpoint or answering an explicit SDD adoption request.
11. Fix failed retained behavior through bounded repair, rerun its affected checks and report remaining gaps.

## Completion of an action

- State the observed result, source/artifact identity, checks actually run, limitations and next useful action.
- For a delegated outcome, return to step 4 while an authorized action within actual limits can close a gap or resolve a blocking uncertainty.
- Compare the verified result with the original request and constraints. For each remaining gap, explain why work stopped, the supporting evidence and what would allow another attempt.
- Keep adaptive development independent of SDD adoption.
