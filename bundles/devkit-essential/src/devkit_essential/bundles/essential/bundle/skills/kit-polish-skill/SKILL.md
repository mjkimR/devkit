---
name: kit-polish-skill
description: >-
  Reviews a drafted agent skill and polishes its trigger description, wording,
  and router structure without changing its behavior. Use only when the user
  explicitly invokes /kit-polish-skill or $kit-polish-skill.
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
   - Assign each target its own `<scratch>/<ordinal>/` in input order, even for identical basenames.
     Before editing, copy the entire target to `<scratch>/<ordinal>/snapshot/<skill-name>/` with its original basename.
   - From this skill's directory, run `python3 scripts/inspect_skill.py <absolute-target-directory>`
     on the target before and after edits. It reports Markdown sizes, name and description lengths
     and local inline link issues. Use the repository size budget in step 5. For complex YAML or links outside simple inline Markdown, inspect manually.
   - Exit 1 means a defect. Exit 2 means incomplete coverage. Resolve every reported manual check
     even alongside defects. If unavailable, count lines, words and bytes per Markdown file with
     `wc -l -w -c`, check frontmatter against Trigger and resolve links relative to their source files.
   - If the job does not fit in one sentence, stop and report `Outcome: needs redesign`, sizes and competing jobs.
   - Identify the job, authority boundaries and completion contract in `<scratch>/<ordinal>/inventory.md`.
     Keep the snapshot as the full baseline. Track affected obligations in step 6 without transcribing unchanged lines.
2. Critique in fresh context. Delegate the critique to a fresh `reviewer`
   subagent every run. Pass the absolute paths of the target skill,
   [roles/critic.md](roles/critic.md), and
   [review-checklist.md](references/review-checklist.md), plus the absolute
   path of the `authoring` bundle's `agent-asset-writing.md` when the
   Constraints above apply it, and tell it to follow `roles/critic.md` as its
   contract. Pass absolute paths to other applicable repository guides and state which rules take precedence.
   Give it the files, not your own conclusions. If the host has no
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
   - Diff the entire snapshot against the target, including additions, deletions and moves.
     For each affected decision, record old and new locations and meaning in the inventory.
     Trace both ends of a move, unchanged callers, read conditions, handoffs and recovery paths.
     Compare actor, authority, condition, required versus optional action, automatic defaults,
     order, exceptions, completion evidence and output. Account for each removed example.
   - Restore lost or changed behavior and report the redesign separately. For example, a fallback
     that applied automatically must still work when the brief omits it. Matching line numbers or
     a green structural check do not establish equivalence.
   - Compare the final structural inspection with step 1. Verify all relative links, including forms the
     helper skips, and each reference's read condition in `SKILL.md`. Confirm trigger limits.
   - Run repository skill and Markdown checks in non-modifying mode. Reuse successful evidence only
     for the same check, inputs, environment and scope. Identify the reused result. Distinguish
     pre-existing failures from regressions. Fix only in-scope defects and report outside failures.
7. Behavior check. Follow [behavior-check.md](references/behavior-check.md) for changes to the
   listing, procedure, routing, authority, delegation, recovery or output, high-stakes actions
   (destructive, publishing or credential-handling), uncertain cuts and user-requested checks.
   For wording alone with none of these triggers, report static comparison and why it suffices.
   After any fix, repeat affected comparisons and checks on the final files.
8. Report:
   - `Outcome: polished / clean / needs redesign`
   - `Purpose: met / at risk` with the critic's reason, even when the outcome is clean. Report `at risk` while a
     purpose proposal from either round stays open; if you rejected it, give the reason. If the run ends before a
     critique, report `Purpose: not checked` with the cause.
   - Before/after sizes and changes by pass.
   - `Critique: applied N, rejected M, proposed K` across both rounds. Account for each rejected
     part, unapplied behavior proposal and uncertain line kept, with a reason.
   - Decisions compared, checks run or reused, results, skipped checks and remaining gaps.
