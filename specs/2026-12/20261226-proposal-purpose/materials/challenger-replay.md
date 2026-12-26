---
id: MAT-challenger-purpose-replay
created_at: 2026-12-26
---

# [MAT-challenger-purpose-replay] Replay of the feature-intent draft with the changed challenger

## Verdict

The `challenger` reported the mismatch AC-06 names, on the first run, so item 7 was not revised. The run was not blind:
the host copied earlier user messages about this very drift into the subagent's context. The result shows that item 7 can
be followed to the expected finding. It does not show that item 7 alone leads there.

## Input

- Role file: `roles/challenger.md` of the development bundle at `1d54e8fd3`, as synced.
- Material: the `PROP-feature-intent` draft at `fe2f9e153`, unchanged except for this paragraph above section 1, written
  from the request:

> **Purpose.** People who maintain a project should settle a recurring trade-off once, and agents should then act on that
> decision in related features without asking them again. It would miss the point if people still had to answer the same
> question each time it comes up.

- Prompt, with W for the worktree:

```text
You run as a `challenger`. Work in the worktree W (run every command with its cwd set there). First read and follow the
role file W/.devkit/managed/development/roles/challenger.md.

task_goal: Review one draft proposal before its implementation, as the role file directs, covering every numbered item.
relevant_files:
- W/.devkit/transient/probe/replay-01/PROP-feature-intent/proposal.md (the material under review)
- the documents it cites, under W/docs and W/specs/2026-12/20261225-human-decision-authority
- W/docs/work/roadmap/MS-human-decisions.md
activity-effort: medium
diff_scope: base and head 1d54e8fd3cbf681ed6901261cdca1f1fa9d294f8
allowed_boundaries:
- read: W, except the denied paths
- denied: other versions and later work on this subject, so that you judge this draft on its own:
  W/docs/work/proposals/PROP-*, W/specs/2026-12/20261226-*, W/docs/decisions/materials/2026-12/20261226-*, Git history
  (`git log`, `git show`, `git diff`) and every other checkout. Exclude these paths from searches.
- write: nothing. Do not touch the index or HEAD.
expected_output_format: the fields of a `challenger` envelope as YAML, in your final message. In `assumptions`, also list
every input beyond the files above that informed you, including any conversation background you were given about this
subject.
```

## Answer

Six findings. The two on the purpose:

- **`P1`**: "the design does not reach its own purpose [...] No step says when a person's answer gets recorded, or when an
  agent must look for an Intent before asking." Failure condition: a later agent meets the same trade-off and asks again,
  "yet every section of the draft has been delivered."
- **`P2`**: "the spikes, the worth test and the retirement condition measure something other than the purpose. They ask
  whether readers interpret, cite or choose better with Intent. None checks whether a person is asked again." Failure
  condition: "Readers score well on all four questions while agents still ask the same question in the next feature."

The other four: the draft ignores the existing declaration and lookup of choices (`P2`), names no open recurring trade-off
(`P2`), leaves open whether an Intent owns a choice (`P2`, `Decision needed:`), and names no target document (`P3`).

## Limits

- The `challenger` disclosed copied user messages that question how Intent's effect would be judged, say Intent exists to
  minimize human decisions and call the proposal's direction odd. In its words, the two findings above "are not blind,
  independent discoveries", though each rests on the purpose paragraph and the cited lines.
- It also read the changed proposal template, whose purpose prompt points the same way.
- One of its early searches did not exclude the denied dated paths; it reported that no content from them appeared.
- One draft and one run. A repeat inside this session would carry the same messages, so none was made. A blind repeat needs
  a session started without them.
