# Repository roadmap

Milestones are `MS-<slug>.md` documents created from the deployed milestone template, at the global roadmap root
`docs/work/roadmap/` or, for a package registered in `[[tool.docs.namespaces]]`, at its namespace roadmap root
`docs/packages/<name>/work/roadmap/` (`ADR-namespace-milestone-roots`). Done and dropped milestones live in the same
docs root's archive, `docs/_archive/work/roadmap/` or `docs/packages/<name>/_archive/work/roadmap/`
(`ADR-docs-root-archive-placement`), and a lifecycle move stays inside the milestone's docs root. IDs stay repository-wide. User and agent
jointly review each theme and decompose it into direct proposal members.

List exact proposal anchor IDs in the milestone's optional `proposals` frontmatter field.
Each proposal can appear once across all roadmaps. Keep the body focused on the theme.
SDD handoff and Adaptive pickup remove the consumed entry. Specs have no membership.
Use Git history to recover former placement (`INV-request-ownership#origin-is-history`).
To verify a completed transfer, check the retained source, pickup evidence, outcome and verification file
(`INV-request-ownership#completion-proof`). For SDD delivery, check the completed spec and landed changes.

Milestones are loosely managed themes. Prefer a multi-unit phase, release or architectural theme advancing
`ARCH-01-introduction-and-goals` over a milestone that only sequences one proposal; a theme may begin with one proposal
while additional scope is not authored. Use unit `depends_on` for proposal and spec prerequisites.
A milestone can depend only on other milestones.

Exit conditions are recommended to state observable phase-level outcomes and capability boundaries. Keep CLI flags, branch
names, file layouts and scenario tests in proposals/specs. Use devkit docs list milestone to discover current
milestones (the current directory's namespace plus the global ones; --all-namespaces for every root) and --history
to include done/dropped records. Close planned/active milestones through Backlog after reviewing decomposition, direct proposal work and the
exit condition. Confirm both Completion review assertions with status done in one commit. Missing assertions
are unconfirmed; disappearance or handoff alone proves no delivery. Actual semantic scope changes reset both to pending; normal handoff does not.
Unchanged approval persists across interruption after rechecking facts; changed facts require reconfirmation.
Done records stay as written unless merged; extending a done milestone's own scope needs user-owned reopen to active
or another milestone. Repeated close of unchanged done writes nothing; dropped milestones are not close candidates.

On the user's Backlog decision, small milestones of any status may merge into a broader theme milestone
(`ADR-milestone-merging`). Combine their `proposals` lists without duplicates and add the merged IDs to
the theme's `aliases`. Delete the merged files in the same commit and run `devkit rules fix` to update
references between milestones. Completed specs and Git keep the delivery record. Remaining scope moves to draft proposals in the theme, which stays planned or active while
scope remains and becomes done only through both confirmations. A merge is not an in-place extension.
