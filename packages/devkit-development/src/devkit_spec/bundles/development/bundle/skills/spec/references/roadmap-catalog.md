# Repository roadmap

Milestones are `MS-<slug>.md` documents with a word-led slug (for example `release-1-0`) at the global roadmap root
or a registered namespace's roadmap root. Discover them with `devkit docs list milestone`, which follows the current
directory (`--all-namespaces` shows every root, `--history` adds done/dropped).

## Goal and membership

- Cite the goal in `ARCH-01-introduction-and-goals`.
- Milestones are loosely managed themes: user and agent jointly review a multi-unit phase, release or architectural
  theme and decompose it into direct PROP members. A theme may initially have one proposal while broader scope is
  unauthored; prefer a broader theme over a milestone that only sequences one proposal.
- List exact PROP anchor IDs in the milestone's optional `proposals` field. Count a queued successor only by its own ID.
  Keep each proposal in at most one milestone across all namespaces, including archived milestones.
  To find its owner, run `devkit docs refs PROP-<slug> --direction in -n 0` and check the matching lists.
- Reserve unit `depends_on` for PROP/SPEC prerequisites and milestone `depends_on` for milestone prerequisites.
- Handoff removes the proposal from the list. Check Git for historical placement and verify delivery separately.

## Exit condition

Exit conditions are recommended to state capability boundaries and prefer observable phase-level outcomes over CLI
flags, branch names, file layouts and scenario tests, which belong in proposals/specs.

## Lifecycle

Creation, placement, status changes, close, drop, reopen and merge follow [Backlog](backlog.md) Milestones and
[milestone completion](milestone-completion.md).
