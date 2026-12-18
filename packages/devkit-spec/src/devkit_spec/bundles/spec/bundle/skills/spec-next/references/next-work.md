# Choose the next repository work

Use this when no Unit is in progress (a fetched plan-/dev- branch for the slug also counts). Never resume a task only
because its branch exists. Recommend; do not start, accept or activate anything.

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
   - Collect all proposal anchors under `docs/proposals/` and spec anchors under `specs/`, including rejected
     proposals and completed specs. Keep each draft's `namespace` (default global) in the recommendation.
   - In `docs/` and every registered `docs/packages/<name>/`, resolve the complete milestone set from `roadmap/`,
     `_archive/roadmap/` and legacy `roadmap/_archive/` before filtering history.
   - Read status, membership, `needs_decompose`, ordering fields and both kinds of `depends_on` from snapshot
     frontmatter. A milestone is ready only when every prerequisite ID resolves to a done or dropped milestone.
2. Apply the [direct unit prerequisite procedure](#direct-unit-prerequisite-procedure) to every candidate, including
   critical drafts. Eligible drafts are unit-ready with status `draft` and no true `needs_decompose`, at any `size`.
3. Rank eligible drafts by enum, not text:
   1. Critical drafts first, whatever their milestone, by milestone state: active, ready planned, none, unready
      planned, done, dropped.
   2. Then milestone groups: active, ready planned, none; ties by milestone `created_at`, then ID.
   3. Within a group: priority critical/high/medium/low (default high), size S/M/L/XL (default M), draft
      `created_at` (missing sorts last), draft ID.
4. Recommend Planning for the first eligible draft; start it only on an explicit task instruction.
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
2. A direct `depends_on` edge is satisfied only by an exact ID resolving to one SPEC with `status: completed` in that
   snapshot. No dependencies means unit-ready. Do not recursively reopen a completed SPEC's prerequisites.
3. Report each blocked candidate with the prerequisite ID and reason (unfinished proposal, rejected proposal,
   unfinished spec, invalid/unknown target). Missing, ambiguous or malformed evidence is a Backlog repair action. A
   critical blocked draft stays blocked.
4. Explicit user pickup can override order: show the unsatisfied IDs and record the override in proposal Planning decisions or `spec.md`. It cannot waive malformed references or cycles.
