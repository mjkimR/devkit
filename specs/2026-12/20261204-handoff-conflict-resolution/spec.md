---
id: SPEC-handoff-conflict-resolution
title: Settle handoff reference-rewrite conflicts at integration without a manual base merge
summary: Handoff rewrites of sibling proposals' citations force a manual base merge at most integrations of a multi-proposal milestone; give the Host a mechanical resolution so these conflicts need no hand work.
status: in-progress
created: 2026-12-04
related_capabilities:
  - CAP-DLV-proposal-handoff
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-handoff-conflict-resolution] Settle handoff reference-rewrite conflicts at integration without a manual base merge

## 1. Problem Statement & Motivation

Handed off from proposal PROP-handoff-conflict-resolution on 2026-12-04.
- **Preserved Materials**: `docs/materials/2026-12/20261204-handoff-conflict-resolution`
- Target Docs Blueprint: `PROP-handoff-conflict-resolution-target` (Living Spec targets for this plan and reconcile.md)

### Source feedback

- `FB-handoff-rewrite-conflicts-recur-in-milestone`: the manual base merge that handoff reference rewrites force at
  milestone integrations.

### Background

Each handoff commit rewrites citations in sibling proposals on its own `dev-<slug>` branch. The base then deletes or
changes those siblings at their own handoff or acceptance, so integration stops with `WORKTREE_MERGE_CONFLICT` on
`docs/proposals/PROP-*/proposal.md` (modify/delete or one-line ID conflicts), and once on a promoted ADR's citation
line. In one milestone of nine sibling proposals 4 of 15 Development integrations stopped this way, with 10
conflicted files; none needed a design choice. The manual recipe in `CAP-DLV-proposal-handoff` 4.3 (take the base
version, then `devkit rules fix`) never checks what the discarded side changed and fails on a path the base deleted.

Planning chose a Host-run CLI command in the `proposals` feature of `devkit-spec` that classifies each unmerged path
three-way against the merge base and settles only the ID-only ones (`CAP-DLV-proposal-handoff` rules 3-5).
Integration (`packages/devkit/`) does not change. Replay and classification:
`docs/materials/2026-12/20261204-handoff-conflict-resolution/conflict-replay.md`.

## 2. User Stories

- **US-1**: As the Host merging the base into a task worktree, I want one command to settle the conflicts that only
  handoff ID rewrites caused, so that a milestone integration needs no hand-settled merge.
- **US-2**: As the Host, I want every conflict that holds a real edit left unmerged and listed with its reason, so
  that no edit is dropped silently.

## 3. Non-Goals

1. **Scope Excluded**: integration settling these conflicts itself (`devkit integration integrate` and its settler);
   any change to `RULE-document-reference`, the handoff rewrite or an ADR under `docs/decisions/`; a `PADR-` to `ADR-`
   map; writing merged content, committing or aborting the merge; settling rename and other conflict types.
   - **When to Reconsider**: when the remaining stop at integration still costs too much, integration can reuse this
     classifier.

## 4. Acceptance Criteria & Behavioral Contracts

Fixtures are real Git repositories in which `HEAD` is the task branch (stage 2, `task`) and `MERGE_HEAD` the base
branch (stage 3, `base`). "Declared" means a `specs/<YYYY-MM>/<dir>/spec.md` whose frontmatter `id` is
`SPEC-<slug>` in the committed tree of `HEAD` or `MERGE_HEAD`.

### [AC-01] A modify/delete conflict yields to the deletion when the modifying side is ID-only

- **Given** a merge in progress where one side deleted `docs/proposals/PROP-a/proposal.md` and the other side's only
  change against the merge base rewrote the sibling ID PROP-b to SPEC-b (declared) in its references, in either direction,
  while the working tree still holds the PROP-b proposal declaring its ID
- **When** `uv run devkit spec proposal settle-conflicts` runs
- **Then** the path is gone from the index and the working tree, the output holds
  `[SETTLED: docs/proposals/PROP-a/proposal.md kept=base result=deleted]` (`kept=task` when the task side deleted
  it), `git ls-files -u` is empty, `HEAD` is unchanged, `MERGE_HEAD` still exists and the exit is `0`

### [AC-02] An ID rewrite yields to a real edit on the other side

- **Given** a content conflict where the task side only rewrote a bracketed PROP-b reference to SPEC-b in a code span and the base side added
  prose on the same lines
- **When** the command runs
- **Then** the base side's committed stage is in the index at stage 0 and in the working tree byte for byte, the
  output holds `[SETTLED: <path> kept=base result=content]`, and with the sides swapped it holds `kept=task`

### [AC-03] Crossing rewrites keep the base side

- **Given** a content conflict on one line of an ADR under `docs/decisions/` where the task side rewrote one sibling
  `PROP-` ID and the base side another, both declared
- **When** the command runs
- **Then** the base side wins: `[SETTLED: <path> kept=base result=content]`

### [AC-04] Conflicts other than ID-only rewrites stay unmerged with a reason

- **Given** unmerged paths where both sides made non-ID edits, where a side's only difference is a `PADR-` reference,
  where a side rewrote PROP-c while no tree declares SPEC-c, where the merge-base stage is not valid UTF-8 or its
  frontmatter does not parse, where the path has no merge-base stage (add/add), where the path is not Markdown, and
  where it lies outside `docs/` and `specs/` or in a completed spec bundle outside its `feedback/`
- **When** the command runs
- **Then** each such path keeps its stages and its working-tree file, the output holds
  `[UNSETTLED: <path> reason=content|unreadable|no-base|not-markdown|outside-scan]` accordingly, the
  `SPEC_CONFLICTS_REMAIN` notice is on stderr, `[NEXT_CMD: ...]` is absent and the exit is `1`

### [AC-05] The command refuses outside a merge

- **Given** a worktree with no merge in progress (`MERGE_HEAD` absent)
- **When** the command runs
- **Then** it exits `2` with `SPEC_MERGE_NOT_IN_PROGRESS` and the index and working tree are unchanged

### [AC-06] Output follows the agent output contract

- **Given** a merge with settled and unsettled paths, or with none remaining
- **When** the command runs with text and with `--format json` output
- **Then** text prints one `[SETTLED]` per settled path and one `[UNSETTLED]` per unsettled path in path order, then
  `[CONFLICTS: settled=<n> unsettled=<n>]`, then `[NEXT_CMD: uv run devkit rules fix]` only when no unmerged path
  remains; JSON is one object with `settled` (`path`, `kept`, `result`), `unsettled` (`path`, `reason`),
  `next_command` (`null` while paths remain) and `notices`

### [AC-07] Guidance and contract name the command

- **Given** the `spec-integrate` recovery reference and the `spec-next` post-handoff reference
- **When** a reader follows "Base merge after a Git refusal" or "Sibling drafts"
- **Then** the recovery runs `devkit spec proposal settle-conflicts` right after `devkit generated resolve` and
  resolves by hand only what it lists as unsettled, the sibling section points to that recovery instead of
  `git checkout --theirs`, and `CAP-DLV-proposal-handoff` documents the command, its output and its codes with rules
  3-5 current

### [AC-08] The four milestone merges settle completely

- **Given** the merges `ddd0dc4e6`, `8efdcf2cf`, `e1631e2ba` and `4beac93d7` replayed in a scratch clone (first parent
  checked out, second parent merged without committing)
- **When** the command runs in each
- **Then** all 10 conflicted files are settled with the sides of the replay table and each run exits `0`

## 5. Assumptions

- The task side is `HEAD` and the base side `MERGE_HEAD`, as in the recovery, which merges the base into the task
  branch.
- A stage that cannot be read only stops that stage from being ID-only (rule 3): when the other side is ID-only, the
  unreadable side's committed stage wins unchanged; a path is `reason=unreadable` only when no side is ID-only and a
  stage could not be read.
- A path is a content or modify/delete conflict only when its stage 1 is the merge base's blob at the same path and
  each present side stage is that side's committed blob at the same path; anything else (renames, criss-cross virtual
  bases) is `reason=conflict-type`. A non-regular file (symbolic link, submodule) is `reason=outside-scan`, like the
  handoff scan, which skips symbolic links.
