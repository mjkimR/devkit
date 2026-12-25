# Post-handoff link check

Run after `devkit spec proposal handoff <slug>`, before editing unresolved links. Follow each other warning's
`[FIX]`. After
`accept-plan --mode accept_and_handoff`, the handoff is still `not_started`: follow
[acceptance and handoff](../../spec-review-proposal/SKILL.md) steps 5–6 for fresh checks, task evidence and the
`--effort` command before this procedure.

Review every unresolved link or rewritten reference the handoff reports (`SPEC_PROPOSAL_LINK_UNRESOLVED`,
`SPEC_PROPOSAL_REFS_REWRITTEN`), including those outside the new spec and promoted ADRs. In JSON, read
`unresolved` and `rewritten` on the handoff result.

- The plain handoff commits nothing: commit these fixes with its writes.
- For an adopted request, check the original proposal identity and `pickup.yaml` in dated materials.
- Keep returned attempts unchanged except for live feedback references.
- The composed handoff (`--effort`) already committed its transaction (`commit=`): commit the fixes on `dev-<slug>`
  as a later Host commit before a worker starts.

1. Review each `[UNRESOLVED_LINK: ...]` at the reported file and line. Resolve reference definitions from the
   file's original directory, including files moved or merged into materials.
2. Review fenced examples before editing. Keep intentional illustrations unchanged.
3. Leave a sibling draft's own `../proposal.md` unchanged.
4. For a stale live link, point it at the replacement material or cite the new spec or promoted ADR by full ID
   (`` `SPEC-<slug>` ``, `` `ADR-<slug>` ``). Remove obsolete links.
5. Reread each `[REWRITTEN: ... kind=id]` line outside the new spec and promoted ADRs. Where it meant the proposal as
   an origin, reword it to stay true ("split off from the original proposal of `SPEC-x`").
6. Run `devkit rules check` and fix reported issues until it passes.

## Sibling drafts

The handoff also rewrites a sibling draft's `depends_on` and ID references to the handed-off proposal, even when the
sibling is in its own Planning: a skipped `depends_on` would dangle once `dev-<slug>` lands. When the sibling's
Planning merges into the base first, merging the base into `dev-<slug>` conflicts in
`docs/work/proposals/PROP-<other>/`. Settle those conflicts with the base-merge recovery of the `spec-integrate` skill
(`references/recovery.md`): `devkit spec proposal settle-conflicts` keeps the other side of each ID-only rewrite, and
`devkit rules fix` then rewrites each citation the reference rule reports as `PROP-<slug> was handed off` to
`SPEC-<slug>`.
