---
name: polish-skill
description: >-
  Reviews a drafted agent skill and polishes its trigger description, wording,
  and router structure without changing its behavior. Use only when the user
  explicitly invokes /polish-skill or $polish-skill.
---

# Polish Skill

Run only when the user explicitly invokes this skill.
Remove what the agent running the skill does not need, and keep its behavior.

## Input

Take one or more skill directory paths. Without a path, polish the skill created
or edited in this conversation. If more than one skill qualifies, or none does,
ask. With several paths, run steps 1-8 separately for each skill and report
each separately.

## Constraints

- Preserve behavior: every directive, safety or scope boundary, completion
  criterion, output contract, and example the procedure depends on survives,
  rewritten or moved but not lost.
- Treat a behavior change as a redesign: report it as a proposal and leave it
  unapplied.
- Modify files only inside the skill directory; scratch copies (snapshot,
  inventory) go in `<scratch>` (see Procedure).
- If the repository has `.devkit/` and the target skill sits under
  `.devkit/managed/` or a projected skill root (`.claude/skills/`,
  `.agents/skills/` and similar roots that `devkit sync` writes), edit
  nothing: report it and point at its source bundle or `devkit override`.
- When the frontmatter `description` changes, keep any other copy of the
  description inside the skill directory (for example `agents/openai.yaml`)
  consistent with it.
- If the skill needs no change, report it as clean instead of inventing edits.
- If the repository holding the skill has the `authoring` bundle installed
  (its `.devkit/managed/authoring/` directory exists), read
  `.devkit/managed/authoring/instructions/agent-asset-writing.md` there and
  apply it where it differs from this skill's checklist. Otherwise use
  [review-checklist.md](references/review-checklist.md) alone.
- If the repository has another authoring guide or checks of its own, follow
  them where they differ from this skill.

## Procedure

Paths below are resolved from the directory of this `SKILL.md`, not the working
directory. "Markdown files" means every `.md` file in the target skill.
`<scratch>` is the absolute directory that `mktemp -d` prints; create it once
per run, before step 1, and reuse it for every target skill.

1. Baseline.
   - Copy the skill directory to `<scratch>/<skill-name>/snapshot/`.
   - Record sizes with
     `find <skill-dir> -type f -name '*.md' -exec wc -c -l -w {} +`.
   - If the skill's job does not fit in one sentence, stop and report
     `Outcome: needs redesign`, the sizes, and the competing jobs.
   - Write `<scratch>/<skill-name>/inventory.md`: one line per directive,
     boundary, completion criterion, output contract, and needed example, with
     its file and section.
   - Done when `snapshot/` and `inventory.md` exist and the sizes are recorded.
2. Critique in fresh context. Delegate the critique to a fresh `reviewer`
   subagent every run. Pass the absolute paths of the target skill,
   [roles/critic.md](roles/critic.md), and
   [review-checklist.md](references/review-checklist.md), plus the absolute
   path of the `authoring` bundle's `agent-asset-writing.md` when the
   Constraints above apply it, and tell it to follow `roles/critic.md` as its
   contract. Give it the files, not your own conclusions. If the host has no
   `reviewer` subagent, stop and report the missing subagent; do not
   substitute another subagent type. Triage each finding: apply it in steps
   3-5, reject it with a one-line reason, or report it as a proposed behavior
   change. Done when every finding is marked apply, rejected with a reason,
   or proposed.
3. Trigger pass. Check the frontmatter against the Trigger section of
   [review-checklist.md](references/review-checklist.md) and fix each item it
   fails. Done when every Trigger item holds.
4. Bloat and wording pass. Apply the rest of the checklist to every Markdown
   file. Done when each line meets the checklist or is listed for the report
   with its reason.
5. Structure pass. When any Markdown file exceeds the size budget (the
   repository's, otherwise about 500 lines or 12 KiB), or `SKILL.md` mixes
   content every run needs with content only some runs need, read
   [router-split.md](references/router-split.md) and restructure by it. Done
   when every file is within budget or its overrun has a reason for the report
   (for example, one procedure always read whole, or a quoted external
   protocol).
6. Verify, in this order.
   - If the first critique had `must` findings, run one re-critique as in
     step 2 on the edited skill and triage it the same way. Do not run a third
     round.
   - Map every line of `<scratch>/<skill-name>/inventory.md` to its new
     location; restore any item that has none.
   - List relative links with
     `grep -rnoE '\]\([^)#:]+' <skill-dir>`, strip the two leading
     characters from each match, and confirm each target exists relative to
     the linking file. Every reference is linked from `SKILL.md` with a read
     condition.
   - The frontmatter limits in the Trigger section hold.
   - If the repository has checks for skills or Markdown, run them in the mode
     that does not modify files (for example `./check.sh --check`). Fix
     failures in files inside the skill directory; report other failures,
     including ones that existed before, without fixing them.
7. Behavior check. When the frontmatter `description` changed, a procedure
   step was added, removed, reordered, or moved to a reference, the skill is
   high-stakes (destructive, publishing, or credential-handling), a
   line was kept as unsure under the cut test, or the user asks, read
   [behavior-check.md](references/behavior-check.md) and run it against
   `<scratch>/<skill-name>/snapshot/` and the inventory.
8. Report:
   - `Outcome: polished / clean / needs redesign`
   - Sizes before and after, from the step 1 command.
   - Changes grouped by pass.
   - `Critique: applied N, rejected M, proposed K` (totals across both
     rounds), followed by each rejection's reason.
   - Proposed behavior changes, not applied.
   - Items left as-is, each with its reason, including lines kept as unsure.
   - Checks and behavior check run, with results, or why they were skipped.
