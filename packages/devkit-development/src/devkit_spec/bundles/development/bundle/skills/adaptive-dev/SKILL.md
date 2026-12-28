---
name: adaptive-dev
description: Handles product discovery, fixes, implementation and usage verification for adaptive tasks. Use for explicit /adaptive-dev requests even under SDD, work routed to adaptive-dev, or an adaptive task resumed later.
---

# Adaptive development

## Constraints

- Before product actions, resolve the request below.
- If adaptive assets are missing, stop for separate setup. Check `devkit-development`, selection of `development` and `uv run devkit sync --check`. Never switch approaches to proceed.
- On refusal, preserve product files, context, configuration, index, branches and history.
- Keep project and document checks and all existing SDD obligations. Task selection grants no landing authority.
- You are the Host: choose the orchestration, subagents, worktrees and checks that reach the goal. The only fixed limits on orchestration, including project Steering timing, are in [delegation](references/delegation.md#limits).
- Follow the resolved extensions and their documents for domain behavior.

## Resolve the request

For a user's new `/spec` request, use the `spec` skill.
For deferral, backlog review, pickup or a recorded workspace, run `uv run devkit get-context docs`
and read `.devkit/managed/docs/instructions/shared-backlog.md` before acting.
Keep listing and capture separate from intake for the deferred work.
For pickup, check the published owner first and use the resolution below once.
Publish the validated claim before starting delivery.
Immediate work may skip both queue and workspace.

1. Distinguish a separate request from a follow-up, retry, assignment, repair or resume, even before a Unit exists.
   If unclear, ask which request the user means before acting.
2. As Host, use `uv run devkit config task-approach` in the working checkout with one JSON object on stdin.
   For a continuation, go to step 3.
   For new intake only, reuse the request's routing result if available.
   If the new request has no result, assign a globally unique nonsecret `task_id`
   (1–128 ASCII letters, digits, dots, underscores or hyphens).
   For explicit intake send `{"mode":"new","task_id":"build-7","entry":"/adaptive-dev"}` with your ID.
   For ordinary intake omit `entry`. Retain the first successful `task` before dispatch.
3. For continuation, including a skill invocation to resume, omit `entry`.
   Independently match the project, goal, active status, expected ID and worktree to the live session,
   attributable handoff or current work record. A branch, assignment ID, file or default alone proves none of these.
   On return, apply the read-only resume checks in [current context](references/current-context.md) before relying on evidence.
   Supply every attributable task object and the actual state (`active`, `finished` or `unknown`).
   Example for active work:
   `{"mode":"continue","task_id":"build-7","state":"active","evidence":[{"task_id":"build-7","approach":"adaptive-dev","origin":"/adaptive-dev"}]}`
4. On exit 2, stop and report the error and its fix. Address policy errors first, including forbidden local overrides.
   For `ARGUMENT_INVALID` correct the input. For `TASK_APPROACH_UNRESOLVED` recover the original evidence.
   On a mismatch or missing attribution, stop and follow recovery in `references/current-context.md`.
   Never retry a continuation as new work.
5. On exit 0, use `project` only for inspection. If `task.approach` is `sdd`, stop adaptive work and
   follow the `spec` skill with the same task for ordinary new work. For a conflicting continuation, stop and report the mismatch. Continue here only for `adaptive-dev`.
   Pass the unchanged `task` (`task_id`, `approach`, `origin`), goal, project and working source in resume instructions.

## During work

- Treat informal ideas as notes and keep the current plan and independent writers running.
- On an explicit decision to defer one, use `shared-backlog` without changing the current task.
- When making a consequential choice, retain its basis by [current context](references/current-context.md#retain-choices).
- Answer questions and honor direct instructions. Recheck only work affected by a factual correction.
- Read [`references/choice-impact.md`](references/choice-impact.md) when asked which choices depend on a premise,
  when evidence challenges an assumption or earlier decision, or before linking a choice to one.
- For explicit `/steer`, follow the [steer skill](../steer/SKILL.md) before further work.
- Read [`references/steering.md`](references/steering.md) when applying a control or restoring convergence.
- Apply the active mode at every step, including retries. Convergence ends when the user asks to continue, by `/steer resume` or in plain words.

## Procedure

1. Read [`references/current-context.md`](references/current-context.md) first when resuming in another session.
   Once per agent context and after context loss, run `uv run devkit get-context development` and read `.devkit/managed/development/context/adaptive-dev.md`.
   Read `.devkit/adaptive-dev.md` if present and check the repository's run instructions.
2. Read [`references/extensions.md`](references/extensions.md) before the first product action in each agent context.
   Run `uv run devkit adaptive extensions show`, read every `entry.read` document and follow matching `entry.routes`.
3. Identify what the user asked you to finish.
   If you set direction for a delegated outcome, read project Steering in full at the outset before defining success,
   framing options or choosing the first experiment.
   For either kind of request, apply the same read before framing any new or reopened design, including after transfer or resume.
   Follow “Read project Steering” in `.devkit/managed/development/context/project-steering.md` for scope and reuse.
   For a specific action such as correcting one example, finish with its usual checks, without a setup interview or extra record.
   For a delegated outcome, read the [representative check](references/evidence-and-iteration.md#representative-check-for-a-delegated-outcome) before choosing the next action.
   Read [`references/discovery.md`](references/discovery.md) when the next action needs clarification or comparison,
   or before adding a capability, setting or API even when the request is clear.
4. Choose the next action from what remains unresolved, even before discovery ends.
   If the method is clear, implement it directly.
   If the method is uncertain, seek reliable external references first unless only local evidence can answer the question.
   Choose the sources that best answer that question.
   Once applicable evidence settles the choice, stop searching and apply it.
   Start or delegate an optional trial only if the remaining uncertainty could change the next action.
   Keep experiments the user requested and all required verification.
5. Read [`references/batch-sequence.md`](references/batch-sequence.md) when the goal looks too large to land in one go or when resuming a sequence.
6. Read [`references/documents.md`](references/documents.md) before splitting work that project documents govern, writing a project document or maintaining formal domain, design or operations documents.
   Write only documents that help the next decision or describe retained behavior.
7. Read [`references/delegation.md`](references/delegation.md) before you delegate, and pick any pattern that fits the work.
   Read [`references/competing-trials.md`](references/competing-trials.md) before comparing competing approaches.
8. Read [`references/evidence-and-iteration.md`](references/evidence-and-iteration.md) before research, experimentation, implementation, usage verification or repair.
   Run the action and verify its retained result.
9. Read [`references/tiers.md`](references/tiers.md) when results need checking and before landing.
10. Read `references/current-context.md` before updating current context, pausing, taking a failure checkpoint or answering an explicit SDD adoption request.
11. Fix failed retained behavior, rerun its affected checks and report remaining gaps.

## Completion of an action

- State the observed result, source/artifact identity, checks actually run, limitations and next useful action.
- For a delegated outcome within the active mode, return to step 4 while an authorized action within actual limits can close a gap or resolve a blocking uncertainty.
- Compare the verified result with the original request and constraints. For each remaining gap, explain why work stopped, the supporting evidence and what would allow another attempt.
- Retire the ID only on completion or explicit return.
  For a recorded workspace, first publish the transition by `shared-backlog`.
  Return ends this attempt and leaves the remaining request unassigned.
  A pause, batch landing or failed final check leaves the task active.
  A surviving checkpoint cannot reactivate a finished task.
- Keep adaptive development independent of SDD adoption.
