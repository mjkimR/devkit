---
name: spec-review-proposal
description: Supports requests to review a committed proposal and PADRs, answer design questions, refine Planning before `plan-accept` and run the acceptance, landing and handoff sequence, including handoff after direct acceptance.
---

# spec-review-proposal: Proposal review and refinement

In `direct` and `orchestrated` mode, the Host applies the user's decision or the [completion policy](../spec/references/completion.md#policy).
This skill grants no acceptance, merge or Development authority.
For handoff from an already accepted base, start at step 5 with the landed revision.
For review or refinement alone, stop after the requested work without invoking acceptance.

## Procedure

1. Read the proposal, every PADR and the envelopes at the current committed source SHA on `plan-<slug>`. Optionally run `devkit spec proposal report <slug> --source-sha <sha>` for a briefing or template.
2. Explain each decision's problem, choice, rejected alternatives and consequences, highlighting changed ones; name scope impacts, effort and support-role gaps, open decisions, waivers and unverified areas.
3. Before an edit, take exclusive ownership of the Planning worktree from the Host.
   Never edit beside a running worker. For a design change after acceptance, use a follow-up proposal.
   Change `plan-<slug>` through `devkit workflow next --unit <proposal-dir>`, commit and return the head and ownership.
   Review the updated head before presenting it for acceptance.
4. When readiness holds, present the [purpose](../spec/references/proposals-catalog.md#purpose) with its `Assumed:` marks, the findings, committed source and prospective effects to the user.
   Under `ask`, obtain conversational approval for those effects.
   For optional notes in the Planning worktree, have the Host follow “Before worktree removal” in
   `.devkit/managed/development/context/working-context.md` while task evidence is active.
   Then the Host runs `devkit spec proposal accept-plan <slug> --by user|policy --mode accept_only|accept_and_handoff [--effort low|medium|high]`
   itself from the base checkout. Supply `--effort` for `accept_and_handoff`.
   For identified work, include `--task-context JSON`. Use no `git-operator` job for this merge or cleanup.
   - Composed acceptance merges a conflict-free moved base itself. Git conflicts or a change to the reviewed proposal scope on the target cause refusal before the acceptance commit.
     Merge the base into `plan-<slug>` only to resolve such a refusal.
     Run `devkit rules fix <proposal-dir>` and commit its repairs because the merge gate skips unchanged files citing renamed or handed-off IDs.
   - A refusal in preparation leaves nothing written. Prepare the source as the code directs.
     If the head changes, review it again and recheck readiness and approval for that source before retrying.
     Otherwise retry once the cause is resolved.
   - A refusal after the acceptance commit returns `needs_recovery` with `completed_steps`.
     The Host takes back the accepted, unmerged `plan-<slug>` and inspects actual Git and worktree state.
     Follow the reported code to prepare the source on that branch (including a base merge and `devkit rules fix` when called for).
     Only then rerun the same command. Never make a rerun that would repeat a deterministic refusal.
   - On success, acceptance merges the Planning branch and cleans it up. Verification is pending and handoff has not started.
5. Land and verify the result. Synchronize and check the landed head in fresh processes by steps 6-9 of the `spec-integrate` skill before any handoff.
   If this run requests acceptance only (`accept_only`), report the result and stop here.
   After these checks, recover the original task evidence and match the active work.
   Revalidate with `devkit spec policy --task-context JSON` before using a handoff command.
   Include additional matching references in its `--task-context` argument. Stop on conflict or missing evidence.
6. Run `devkit spec proposal handoff <slug> --effort low|medium|high` from the base checkout with `--task-context JSON` for identified work.
   After composed acceptance, once those checks pass, use the mode, scope and effort `accept_and_handoff` returned.
   Revalidate changed scope. For an already accepted base (a direct acceptance included), present the worktree
   and setup effects and obtain approval under `ask`.
   - Once authorized, in `orchestrated` mode the Host dispatches one `git-operator` `handoff` job per [dispatch](../spec-orchestrate/references/git-operator-dispatch.md).
     In `direct` mode the Host runs the command itself.
   - Never call a pending continuation a completed handoff. For mechanics and recovery, follow the [worktree procedure](../spec/references/worktree.md) §1.

## Completion

- For review, present the result bound to the committed `plan-<slug>` head to the user.
- Acceptance and handoff results report the CLI operation, selected effort and completed effects.
