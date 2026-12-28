# Choose the next repository work

Use idle selection when no work is in progress. Verify work on a branch from its records before offering continuation.
Recommend without selecting a task, starting work, accepting a proposal or activating a milestone.

## Base snapshot

1. Before enumerating candidates, resolve the local base once from the repository root with
   `git --no-lazy-fetch rev-parse --verify '<base>^{commit}'`. Report the base ref and full commit SHA.
2. Enumerate paths with `git --no-lazy-fetch ls-tree -r --name-only <sha> -- .devkit/config.toml docs specs`.
   Read each input with `git --no-lazy-fetch show <sha>:<path>` using that same SHA even if the ref moves.
3. If resolution, enumeration or a required read fails, report the failure and stop selection.
   Never fetch or substitute live `devkit docs list` results, working files or activity branch completion.

## Idle selection

1. Use only the [base snapshot](#base-snapshot) for all namespaces and history.
   - Read namespace registrations from `[[tool.docs.namespaces]]` in the snapshot's `.devkit/config.toml` if present.
   - Collect all proposal anchors under `docs/work/proposals/` and spec anchors under `specs/`, including rejected
     proposals and completed specs. Keep each draft's `namespace` (default global) in the recommendation.
   - Apply the ownership checks from `shared-backlog` in `devkit get-context docs` to these inputs.
     For active or paused Adaptive work recommend continuation with original evidence instead of idle selection.
     Exclude returned attempts and rank their queued successors on their own merits.
   - In `docs/` and every registered `docs/packages/<name>/`, resolve the complete milestone set from `work/roadmap/`
     and `_archive/work/roadmap/` before filtering history.
   - Join each exact proposal ID to the owning milestone's `proposals` list.
   - Read status, membership, `needs_decompose`, ordering fields and both kinds of `depends_on` from snapshot
     frontmatter. A milestone is ready only when every prerequisite ID resolves to a done or dropped milestone.
2. Apply the [direct unit prerequisite procedure](#direct-unit-prerequisite-procedure) to every candidate, including
   critical drafts. Eligible drafts are unit-ready with no true `needs_decompose`, at any `size`.
   Rank valid neutral `queued` requests alongside formal `draft` proposals once any reconsideration condition holds.
   Report unresolved conditions, competing owners and invalid anchors separately.
3. Rank eligible drafts by enum, not text:
   1. Critical drafts first, whatever their milestone, by milestone state: active, ready planned, none, unready
      planned, done, dropped.
   2. Then milestone groups: active, ready planned, none; ties by milestone `created_at`, then ID.
   3. Within a group: priority critical/high/medium/low (default high), size S/M/L/XL (default M), draft
      `created_at` (missing sorts last), draft ID.
4. Recommend the first eligible draft. For a neutral request offer pickup and leave the approach open.
   On the user's instruction, follow the `spec` skill's New request procedure.
   For a formal draft recommend Planning unless one of the following applies.
   - If its direction is settled, offer a direct acceptance
     (`devkit spec proposal accept <slug> --by user --direct --check --note "<reason>"`).
   - If it is `session`-depth work, offer a session reclassification (the `spec` skill's `references/backlog.md`).
   - For a draft that shows mixed task kinds or goals that can be verified, shipped and rolled back separately,
     recommend the [split screen](../../spec/references/backlog.md#size-estimates-and-the-split-screen) once before
     Planning; never recommend a split for its `size` alone.
   - Report as Backlog actions: other drafts in unready/done/dropped milestones, `needs_decompose` drafts (split with
     the `decomposer`: the `spec` skill's `references/backlog.md`) and invalid dependencies.
5. When a milestone's known work has finished, offer the
   [milestone completion review](../../spec/references/milestone-completion.md); never close one silently.

## Direct unit prerequisite procedure

Also used for explicit proposal pickup and direct-spec intake. The result schedules work; it is no gate or refusal.

1. For idle selection, reuse the pinned SHA for every candidate. For explicit proposal pickup or direct-spec
   intake, take the [base snapshot](#base-snapshot) first.
2. A direct `depends_on` edge is satisfied only by an exact ID resolving to one valid SPEC with `status: completed` in that
   snapshot. No dependencies means unit-ready. Do not recursively reopen a completed SPEC's prerequisites.
   - For transferred Adaptive work, verify `pickup.yaml`, its retained outcome and its workspace-relative
     verification file at the same SHA. If transfer evidence is missing or uncertain, keep the blocker.
   - Never count a paused or returned attempt, a provenance link or a branch tip as completion.
3. Report each blocked candidate with the prerequisite ID and reason (unfinished proposal, rejected proposal,
   unfinished spec, invalid/unknown target). Missing, ambiguous or malformed evidence is a Backlog repair action. A
   critical blocked draft stays blocked.
4. Explicit user pickup can override order. Show the unsatisfied IDs and record the override and reason in
   proposal Planning decisions or `spec.md`, using `ordering_exception` in pickup evidence for an empty body.
   Keep the edges and blockers. An exception cannot waive malformed references or cycles.
