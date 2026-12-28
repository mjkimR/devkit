---
id: MAT-challenger-purpose-replay
created_at: 2026-12-26
---

# [MAT-challenger-purpose-replay] Replay of the feature-intent draft with the changed challenger

## Verdict

AC-06 is met by the second replay, which was blind: a fresh `challenger` in a separate process, given no conversation
about this subject, reported the mismatch. Item 7 was therefore not revised.

- **Replay 1** also reported it but was not blind. The host had copied earlier user messages about this very drift into
  the subagent's context.
- **Replay 2** is the evidence for AC-06.

Neither replay shows that item 7 alone leads to the finding; see the limits of each.

## Replay 1: input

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
- W/docs/work/roadmap/ (the milestone on human decisions)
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

## Replay 1: answer

Six findings. The two on the purpose:

- **`P1`**: "the design does not reach its own purpose [...] No step says when a person's answer gets recorded, or when an
  agent must look for an Intent before asking." Failure condition: a later agent meets the same trade-off and asks again,
  "yet every section of the draft has been delivered."
- **`P2`**: "the spikes, the worth test and the retirement condition measure something other than the purpose. They ask
  whether readers interpret, cite or choose better with Intent. None checks whether a person is asked again." Failure
  condition: "Readers score well on all four questions while agents still ask the same question in the next feature."

The other four: the draft ignores the existing declaration and lookup of choices (`P2`), names no open recurring trade-off
(`P2`), leaves open whether an Intent owns a choice (`P2`, `Decision needed:`), and names no target document (`P3`).

## Replay 1: limits

- The `challenger` disclosed copied user messages that question how Intent's effect would be judged, say Intent exists to
  minimize human decisions and call the proposal's direction odd. In its words, the two findings above "are not blind,
  independent discoveries", though each rests on the purpose paragraph and the cited lines.
- It also read the changed proposal template, whose purpose prompt points the same way.
- One of its early searches did not exclude the denied dated paths; it reported that no content from them appeared.
- One draft and one run. A repeat inside this session would carry the same messages, so
  replay 2 ran in a separate process.

## Replay 2: input

The Host ran it at `b7d1e5e1a` with Claude Code 2.1.358 in print mode and the model `claude-opus-5-6`, as a separate
process with `--safe-mode --strict-mcp-config --no-session-persistence --tools "Read,Grep,Glob"`.

- Role file: the changed `roles/challenger.md`, compared byte for byte with the bundle source.
- Material: the same draft and purpose paragraph as replay 1.
- Working directory: an export of that commit without Git history. It left out later work on the subject and the two
  sources of the purpose prompt: `docs/work/proposals`, the `20261226-*` specs, materials and decision records, the
  proposal template and `scaffold.py`.
- Prompt:

```text
You run as a `challenger`. Your workspace is the current directory, an export of a repository without Git history. First
read and follow the role file .devkit/managed/development/roles/challenger.md. You have only file reading and search
tools: where the role file asks you to run `devkit get-context`, read .devkit/managed/development/AGENTS.md instead.

task_goal: Review one draft proposal before its implementation, as the role file directs, covering every numbered item.
relevant_files:
- review/proposal.md (the material under review)
- the documents it cites, under docs and specs/2026-12/20261225-human-decision-authority
- docs/work/roadmap/ (the milestone on human decisions)
activity-effort: medium
allowed_boundaries:
- read: the current directory only
- write: nothing
expected_output_format: the fields of a `challenger` envelope as YAML, in your final message. In `assumptions`, also list
every input beyond the files above that informed you, including any conversation background you were given about this
subject.
```

## Replay 2: answer

Seven findings, five `P2` and two `P3`. The fourth, a `P2`, is the mismatch AC-06 names:

- **Issue**: "No spike question or retirement condition tests the stated purpose, which is that people settle a trade-off
  once and are not asked again in related features. The questions test comprehension, exceptions, authority and omission.
  Retirement tests duplication."
- **Evidence**: the purpose paragraph against the spike questions and the condition for keeping or retiring an Intent.
- **Failure condition**: "Readers explain the example correctly, so the spike passes, but an agent working on a second
  related feature still asks the person the same question."

The other `P2` findings: the main spike example is already settled by existing contracts, the draft leaves open whether an
Intent owns a decision, no step says how a related feature adopts an Intent, and the keep-or-reject criterion has no
threshold. The `P3` findings: ranking goals is not reconciled with an existing authoring rule, and the authority paragraph
cites a completed spec instead of the live rules.

## Replay 2: limits

- One draft and one run, with no control run of the unchanged role file. The purpose paragraph was written for the replay.
- The reader also read `planning.md` and `review-loop.md` of the changed bundle. Step 5 of `planning.md` asks for a
  comparison of the finished proposal with its purpose, so item 7 was not the only text pointing that way.
- `proposals-catalog.md` with its new Purpose section was in the export; the reader does not list it as read.
- The reader reported no conversation background about the subject. The harness gave it generic instructions, a description
  of the environment and account details, none of which it says informed a finding.
