# Proposal rejection

Read when rejecting a proposal, removing a legacy `rejected` one from the base or doing a draft with Planning work as a session.

For optional notes in the Planning worktree, as Host follow “Before worktree removal” in
`.devkit/managed/development/context/working-context.md` while task evidence is active.
Do this before deleting the draft, including on session reclassification.

Rejection discards the Planning branch. Never merge a rejected proposal's `plan-<slug>`, and never write `status: rejected` on the base. The Host that received the rejection ends Planning without a worker: from the base checkout it writes one Backlog commit on the base whose message carries the user's decision and its reason, rewritten as one English decision sentence naming `user` as the decider and never as a conversation quote, as every record is; then it discards the branch with `devkit worktree finish plan-<slug> --discard`. Read branch files with `git show <ref>:<path>`, `<ref>` being `plan-<slug>` or, when only the fetched remote branch exists, `origin/plan-<slug>`. If a prerequisite for the base commit fails (a feedback collision, an unresolved live dependency, an edge the user has not disposed of), write no base commit. If an unmerged `plan-<slug>` exists, commit `status: rejected` with the decision sentence there only. Otherwise preserve the draft. Report the blocker and finish once it is cleared.

Run these steps in this order. A draft without a Planning branch takes the same commit and skips steps 2-4.

1. While `plan-<slug>` still exists, write the Backlog commit. It:
   1. writes a rejection ADR under `docs/direction/decisions/` only when the rejection is a lasting decision expected to come up again (a direction deliberately not taken), restating the decision and reason and naming the proposal as a deleted document (`~~PROP-<slug>~~`), never a branch commit;
   2. keeps the Intent record of each answer the user gave for later cases, even without a PADR.
      Read `target-docs.md` and any answers on the branch before discard. Preserve each supporting PADR as an ADR,
      update its citations and omit the deleted proposal from these records.
   3. copies research still useful into the rejection ADR's evidence or a `docs/reference/materials/` document;
   4. moves the open proposal feedback per [feedback retirement](feedback-retirement.md);
   5. applies the prerequisite disposition ([backlog](backlog.md)) to every incoming `depends_on` edge;
   6. removes the proposal ID from its milestone's `proposals` list and deletes the base's draft of the proposal directory;
   7. carries the decision sentence in its message.
2. Close the Planning pull request.
3. Delete a pushed remote branch within existing network authorization, or report it left.
4. When a local branch or worktree exists, run `devkit worktree finish plan-<slug> --discard` from the base checkout. A dirty Planning worktree is refused; never force it.
   If cleanup fails, keep the base commit and report the remaining steps.
5. Leave the last run's open questions unanswered: their records go with the branch.
6. Report the commit, the ADR or why none was written, the preservation paths and, if a branch was discarded, its tip as a recovery point.

A `rejected` proposal on the base is legacy: never resume, accept or start it, never answer its `plan-accept` or set it back to `reviewing`; `devkit rules check -p hygiene` lists it as `SPEC_PROPOSAL_REJECTED_PENDING` until the same procedure removes it, that commit also reverting what the merged Planning branch changed outside the proposal directory (the `feedback-hygiene` playbook).

## Session reclassification of a draft with Planning work

Use this when the user wants a draft done as a `session` and also requests discarding the work on `plan-<slug>`.
Preserve the branch otherwise. The conditions of [backlog](backlog.md) apply to the proposal on the base and on the branch: still
`draft`, no `PADR-*.md` and no marker that excludes it. Otherwise keep its normal route.

1. Show the user the branch with its tip and the Planning work on it. Get one confirmation
   that covers the deletion and the branch.
2. Prepare the deletion commit as [backlog](backlog.md) says. [Feedback retirement](feedback-retirement.md) also moves the
   open feedback that exists only on the branch. Copy research still useful into a `docs/reference/materials/` document.
   Keep lasting answers in the same commit by step 1.2 above.
3. Right before you publish the deletion, and again before you delete the branch, compare its tip with the one you showed. If
   it moved, stop and ask again.
4. Discard the branch by steps 2-4 of the rejection above.
5. Name the deletion commit to the user, and the branch tip as a recovery point.

## Session recovery

If it never integrates, on the user's decision use `git revert` to restore the draft.
Run `git revert --no-commit <deletion-commit>` from a clean base checkout.
Keep each lasting Intent and its supporting sources in the recovery commit, including answers from the discarded branch.
Compare against the base before recovery and preserve subsequent decisions. Resolve conflicts with the user.
Verify the restored draft, feedback and references. Review a milestone closed since pickup before committing.
