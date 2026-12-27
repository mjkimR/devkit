# Feedback preservation before proposal deletion

Read before the Host deletes a proposal without handoff: rejection, authorized draft deletion, decomposition, supersede, abandon or the session reclassification of a queued draft. A handoff carries the feedback itself.

Before removing a draft, preserve each lasting answer from `target-docs.md` and the answers as Intent
on the base in the same commit, even without a PADR. Keep any supporting decision and repair its citations.

For a rejection with a Planning branch or a [draft with Planning work](proposal-rejection.md#session-reclassification-of-a-draft-with-planning-work) done as a session, read the proposal's files from both the base and its Planning branch in steps 1 and 2 (`git show <ref>:<path>`, `<ref>` being `plan-<slug>` or, when only the fetched remote branch exists, `origin/plan-<slug>`); where a feedback file exists on both the branch and the base, the branch copy wins. In step 3, cite the rejection commit, never a branch revision, for a document that exists only on the branch.

1. Run `devkit rules check` on the proposal's `feedback/*.md`. If a file fails or has an unknown status, keep it in place and report it; never assume it is settled.
2. Check every destination path and ID; on a collision keep the proposal. Move each `status: open` file to `specs/<current-YYYY-MM>/feedback/<today-YYYYMMDD>-<name>.md`, keeping its ID, status and observation date; settled records stay in Git history. Never duplicate an observation across decomposed children.
3. In retained documents, turn historical mentions of the proposal, its PADRs and settled feedback into `~~strikethrough~~` references with the source Git revision, and fix relative links of moved files. If a live dependency on the proposal cannot stay valid, keep the proposal and report it.
4. Before deleting the whole proposal directory, verify the user decision, eligibility, incoming reference
   disposition and open feedback, including branch-only items when a Planning branch is discarded. If a step fails, restore the earlier
   moves and keep the proposal.
5. Once `devkit rules check` passes on the retained files, stage only the agreed changes and commit the moves and deletion together.
   Under an Adaptive project default, supply one command-scope declaration per proposal to the staged check
   and the identical trailer in the decision commit. Keep the required reason and preserve trailers through squash.

```sh
git -c devkit.retirement='reject PROP-api7 FB-example=resolved' commit -m "User rejected the API because its consumer retired" --trailer 'Devkit-Retirement: reject PROP-api7 FB-example=resolved'
```

Use the actual action and proposal ID. For a draft use `reject`, `delete`, `session` or `decompose`
(with at least two new draft children naming the parent in `decomposed_from`).
For legacy `rejected` cleanup use `reject`.
For accepted work use `supersede` with one new draft naming it in `supersedes` or `abandon` with one
new accepted rejection ADR citing `~~PROP-<slug>~~`. Include the children, successor or ADR in that commit.
The declaration grants no authorization.

On rejection only, while the Planning branch exists, verify each overlapping feedback ID whose status differs.
Append one space-separated `FB-<name>=<status>` per exception with the branch status (`open`, `promoted`,
`resolved`, `dismissed` or `forwarded`). A reopened item requires a move. A branch-settled item needs none.
Omit these tokens when there are no exceptions. The action `session` accepts no token: if the branch settled an item that is open on the base, move the base copy as open
and name the branch's outcome in the report. Never persist `devkit.retirement` in Git configuration.

Done when that commit exists and the cleanup report names the preservation paths.
