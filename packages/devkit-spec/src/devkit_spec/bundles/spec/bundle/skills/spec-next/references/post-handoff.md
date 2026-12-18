# Post-handoff link check

Run after `devkit spec proposal handoff <slug>`, after following each warning's `[FIX]`. After
`accept-plan --mode accept_and_handoff`, the handoff is still `not_started`: follow
[acceptance and handoff](../../spec-review-proposal/SKILL.md) steps 5–6 for fresh checks, task evidence and the
`--effort` command before this procedure.

Review every unresolved link or rewritten reference the handoff reports (`SPEC_PROPOSAL_LINK_UNRESOLVED`,
`SPEC_PROPOSAL_REFS_REWRITTEN`; JSON `handoff.unresolved`, `handoff.rewritten`), including those outside the new spec
and promoted ADRs, by the steps below. Commit the fixes by handoff variant:

- The plain handoff commits nothing: commit these fixes with its writes.
- The composed handoff (`--effort`) already committed its transaction (`commit=`): commit the fixes on `dev-<slug>`
  as a later Host commit before a worker starts.

1. Fix each `[UNRESOLVED_LINK]`: point it at the new spec or promoted ADR by full ID (`` `SPEC-<slug>` ``,
   `` `ADR-<slug>` ``), or drop it.
2. Fix by hand the links handoff does not rewrite (reference-style links, links in fenced code) until
   `rg -n "\]\([^)]*(PROP-<slug>/|\.\./proposal\.md)" docs specs` returns nothing.
3. Reread each `[REWRITTEN: ... kind=id]` line outside the new spec and promoted ADRs; where it meant the proposal as
   an origin, reword it to stay true ("split off from the original proposal of `SPEC-x`").
4. `devkit rules check` passes.

## Sibling drafts

The handoff also rewrites a sibling draft's `depends_on` and ID references to the handed-off proposal, even when the
sibling is in its own Planning: a skipped `depends_on` would dangle once `dev-<slug>` lands. When the sibling's
Planning merges into the base first, merging the base into `dev-<slug>` conflicts in
`docs/proposals/PROP-<other>/`. Settle those conflicts with the base-merge recovery of the `spec-integrate` skill
(`references/recovery.md`): `devkit spec proposal settle-conflicts` keeps the other side of each ID-only rewrite, and
`devkit rules fix` then rewrites each citation the reference rule reports as `PROP-<slug> was handed off` to
`SPEC-<slug>`.
