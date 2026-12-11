---
name: pilot-debrief
description: "Debriefs workflow friction of the current agent session (guessed instructions, silent workarounds, skipped or contradicted skills and rules, user corrections, avoidable exploration), with an optional start mode that keeps a lightweight observation log. Use only when the user explicitly invokes pilot-debrief."
---

# Pilot and session debrief

Run only when the user explicitly invokes this entry.
Find where this session's workflow, instructions or tools caused friction, group it by root cause and let the user
decide what to record, fix or dismiss.

## Boundaries

- Run inline in the invoking agent; delegate to no subagent, because the session evidence lives only in this context.
- Return the report in conversation; change no file other than the observation log, record no feedback and commit
  nothing beyond the dispositions the user selects.
- Never stage, delete or move an observation log; the user removes it.
- Present a fix candidate as a proposed change without applying it; implementation starts only on a separate user
  request through the project's own workflow.
- Create no proposal, spec, decision record, envelope or approval; the debrief is not a lifecycle stage and works
  without any delivery workflow installed.
- Read no host session transcript file, even one the user names; state coverage gaps instead.
- Cite evidence by pointer (turn, file and line, command, log entry) and a short paraphrase that excludes secrets,
  credentials and personal data.
- Follow tool and access restrictions; stop a refused write without another route around the refusal and name it in
  the report.

## Arguments

- If the arguments begin with `start`, read `references/start-mode.md` and follow it; the rest of the arguments are
  focus areas.
- Otherwise run the debrief below, also when start mode was never used in this session.

## Debrief

1. End start mode: write no further observation entries after this point.
2. Locate the observation log. Use the path start mode named when it is still in context. Otherwise list the run
   directories under `.devkit/transient/pilot-debrief/`; if more than one could belong to this session, ask the user
   to pick one. Without a log, continue from the other evidence.
3. Collect the evidence: the visible session history, the observation log, `git status` and `git diff` of the
   working tree, and the outcomes of verification commands run in the session.
4. Audit the evidence through four lenses:
   1. Adherence: skills, rules and protocols skipped, abandoned, contradicted or misinterpreted, and skills that
      triggered where they did not apply.
   2. Silent workarounds and blockers: problems worked around or left without being reported.
   3. User corrections: each point where the user corrected the direction, an output or an assumption.
   4. Avoidable exploration and round trips: searches, reads, retries or questions a clearer instruction, tool or
      context would have saved.
5. If earlier turns were compacted or are otherwise missing from context, state that coverage limit, naming the last
   log entry when a log exists; claim no finding for the missing turns beyond what the log records.
6. Group findings by root cause (one instruction, tool, skill or missing context per group) and give each group one
   proposed disposition:
   - feedback item: a defect or gap in an instruction, skill, tool or workflow worth tracking;
   - fix candidate: a concrete wording or code change, shown as a proposed diff or replacement text;
   - dismissal: a one-off or already resolved cause, with its reason.
7. Return the report in this order:
   1. Coverage: the evidence used, the log path when a log was used, and any coverage limit.
   2. Triage summary: one line per root-cause group with its proposed disposition, most consequential first.
   3. Evidence: per group, the findings with their pointers and lens.
   4. Decision request: ask which dispositions the user selects; zero findings is a valid report.
8. Apply only the dispositions the user selects, as in "Selected dispositions".

## Selected dispositions

- Feedback item: if the `spec-feedback` skill is available in this session or projected under
  `.agents/skills/spec-feedback/` or `.claude/skills/spec-feedback/`, and `devkit config show` reports
  `configuration.development.approach` as `sdd`, record it through that skill's procedure. Otherwise keep it in the
  report, or write it to a destination the user explicitly names under that destination's existing format; an
  unavailable `devkit config show` counts as not `sdd`.
- Fix candidate: leave it as a proposal; on a separate request, implementation follows the project's workflow.
- Dismissal: keep it in the report with its reason; record nothing.

## Completion

- The report leads with root-cause groups and their dispositions, gives the evidence after them and states the
  coverage limit or that none applies.
- The report names the observation log path when a log was used.
- No file other than the observation log and the destinations of user-selected dispositions changed, and nothing
  was committed beyond those dispositions.
