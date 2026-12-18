---
name: spec-review-proposal
description: Review a committed proposal and PADRs, answer design questions, refine Planning under exclusive worktree ownership, and run the acceptance, landing and handoff sequence.
---

# spec-review-proposal: Proposal review and refinement

Use for proposal review, design questions or requested changes before `plan-accept`, and for the acceptance, landing and handoff sequence in `direct` and `orchestrated` mode, a handoff after a direct acceptance included. It grants no acceptance, merge or Development authority: the Host carries the user's decision or the policy, the `spec` skill's [completion policy](../spec/references/completion.md#policy).

## Procedure

1. Read the proposal, every PADR and the envelopes at the current committed source SHA on `plan-<slug>`. Optionally run `devkit spec proposal report <slug> --source-sha <sha>` for a briefing or template.
2. Explain each decision's problem, choice, rejected alternatives and consequences, highlighting changed ones; name scope impacts, effort and support-role gaps, open decisions, waivers and unverified areas.
3. Before an edit, take exclusive ownership of the Planning worktree from the Host; never edit beside a running worker or reopen an accepted plan (use a follow-up proposal). Change `plan-<slug>` through `devkit workflow next --unit <proposal-dir>`, commit, and hand the head and ownership back.
   Composed acceptance merges a conflict-free moved base itself and refuses before its acceptance commit when Git conflicts or the target changed the reviewed proposal scope. Merge the base into `plan-<slug>` only to resolve such a refusal; then run `devkit rules fix <proposal-dir>` and commit its repairs: the merge can hand off or rename IDs that unchanged proposal files cite, and the merge commit's gate does not check them.
4. When readiness holds, present the findings, committed source and prospective effects to the user. Then the Host runs `devkit spec proposal accept-plan <slug> --by user|policy --mode accept_only|accept_and_handoff [--effort low|medium|high]` (`--effort` is required with `accept_and_handoff`) itself from the base checkout, carrying conversational approval under `ask`; no `git-operator` job runs for its merge or cleanup. Acceptance merges the Planning branch and cleans it up, then yields with verification pending and handoff not started. A refusal in preparation leaves nothing written: prepare the source as its code says, then rerun. A refusal after the acceptance commit returns `needs_recovery` with `completed_steps`: the accepted, unmerged `plan-<slug>` comes back to the Host with the reported code; inspect actual Git and worktree state, prepare the source on that branch (a base merge and `devkit rules fix` when the code calls for them) and only then rerun the same command. Never make a rerun that would repeat a deterministic refusal.
5. Land: synchronize and check the landed head in fresh processes by steps 6-9 of the `spec-integrate` skill before any handoff.
   After these checks, recover the original task evidence, match the active work and revalidate with
   `devkit spec policy --task-context JSON` before using the returned command. Include additional matching
   references in its `--task-context` argument. Stop on conflict or missing evidence.
6. Run `devkit spec proposal handoff <slug> --effort low|medium|high` from the base checkout: after composed acceptance, once those checks pass, with the mode, scope and effort `accept_and_handoff` returned, revalidating changed scope; for an already accepted base (a direct acceptance included), after presenting its worktree and setup effects and obtaining approval under `ask`. In `orchestrated` mode, once these conditions hold, the Host dispatches this command as one `git-operator` `handoff` job by the `spec-orchestrate` skill's [dispatch](../spec-orchestrate/references/git-operator-dispatch.md) instead of running it; in `direct` mode it runs the command itself. Never call a pending continuation a completed handoff. Mechanics and recovery: the `spec` skill's [worktree procedure](../spec/references/worktree.md) §1.

## Completion

- The review is bound to the committed `plan-<slug>` head and presented to the user.
- Acceptance and handoff results report the CLI operation, selected effort and completed effects.
