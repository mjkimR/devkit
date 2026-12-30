---
name: kit-skillify
description: >-
  Turn the current task or a named part of it into a reusable skill owned by this repository.
  Use only when the user explicitly invokes $kit-skillify or /kit-skillify.
---

# Capture a repository procedure

Run only when the user explicitly invokes this skill.
Use the current task. If given a focus, narrow the capture to it.
Keep the task's workflow and permissions, even when this skill is installed globally.
Capture authorizes a first local skill within scope. It grants no setup, replacement or publication rights.

## 1. Keep working

1. Keep observations in conversation only until the work and checks finish.
   Use visible inputs, decisions, commands, failures and verified results. Never collect transcripts.
2. Look for a matching repository skill by purpose and trigger, including unselected bundle sources.
   Preserve its activation. A match alone never starts it. If already running, keep its required steps.
3. Before a choice that depends on local conditions, use the lookup in [reuse](references/reuse.md).
   If document support is missing, continue independent work and include the gap in setup below.
4. Finish the task and run its checks. A failed check cannot support a success claim.

## 2. Capture what worked

1. Use [repository setup](references/setup.md) to check the provider, destination and any missing support.
   If a skill already matches, reuse its source.
   Put any extension, including the review instructions below, in the single decision batch in step 3.
   Skip the first-capture steps and go to Review once. Never create a second skill to bypass review.
2. Otherwise prepare only the missing setup within scope.
   Choose a task name such as `regenerate-fixtures`.
   If no procedure is verified or the destination is blocked, report the gap and continue to step 3.
3. For a first capture, write `skills/<name>/SKILL.md` in the repository bundle source.
   Include `name` and `description` in YAML frontmatter and require explicit user invocation in both description and body.
   State inputs, supported repository cases, verified steps in order and observable success.
   Label heuristics with their conditions. Omit unsupported steps, one-off details, secrets, personal data and raw logs.
   Keep mandatory checks in the procedure itself, even when lookup fails.
   For example, reset the cache on a stale-cache diagnostic, regenerate and always compare the fixtures.
4. Copy [reuse](references/reuse.md) into the new skill's own `references/reuse.md`.
   Add these instructions around the task steps, with the link relative to the new skill.

   > Before a context-dependent choice, follow [Lookup](references/reuse.md) including unlinked findings.
   > After the task and checks, follow [Review](references/reuse.md) once in this session.

5. Inspect the trigger, inputs, branches, commands, mandatory checks, success criteria and relative links.
   Register and verify the new skill by [repository setup](references/setup.md).

## 3. Review once

Apply Review in [reuse](references/reuse.md) once in this session, combining any review due from the task.
Report the saved source and verified invocation or the remaining gap. Keep the main result intact.
