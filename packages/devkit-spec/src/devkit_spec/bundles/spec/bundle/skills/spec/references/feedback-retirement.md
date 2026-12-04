# Feedback preservation before proposal deletion

Read before the Host deletes a proposal without handoff: rejection, decomposition, supersede, abandon or the session reclassification of a queued draft. A handoff carries the feedback itself.

For a rejection, read the proposal's files from its Planning branch in steps 1 and 2 (`git show <ref>:<path>`, `<ref>` being `plan-<slug>` or, when only the fetched remote branch exists, `origin/plan-<slug>`); where a feedback file exists on both the branch and the base, the branch copy wins. In step 3, cite the rejection commit, never a branch revision, for a document that exists only on the branch.

1. Run `devkit rules check` on the proposal's `feedback/*.md`. If a file fails or has an unknown status, keep it in place and report it; never assume it is settled.
2. Check every destination path and ID; on a collision keep the proposal. Move each `status: open` file to `specs/<current-YYYY-MM>/feedback/<today-YYYYMMDD>-<name>.md`, keeping its ID, status and observation date; settled records stay in Git history. Never duplicate an observation across decomposed children.
3. In retained documents, turn historical mentions of the proposal, its PADRs and settled feedback into `~~strikethrough~~` references with the source Git revision, and fix relative links of moved files. If a live dependency on the proposal cannot stay valid, keep the proposal and report it.
4. Once `devkit rules check` passes on them, commit the moves and the deletion together. If a step fails, restore the earlier moves and keep the proposal.

Done when that commit exists and the cleanup report names the preservation paths.
