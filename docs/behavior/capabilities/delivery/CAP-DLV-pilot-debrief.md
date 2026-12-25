---
id: CAP-DLV-pilot-debrief
title: Pilot and session debrief
summary: "An opt-in user-invoked skill debriefs workflow friction of the current agent session, with an optional start-mode observation log, and proposes dispositions without changing the repository on its own."
area: delivery
status: active
entrypoints:
  - bundles/devkit-catalog/src/devkit_catalog/pilot_debrief/bundle/skills/pilot-debrief/SKILL.md
created_at: 2026-12-11
usecases:
  - UC-debrief-an-agent-session
---

# [CAP-DLV-pilot-debrief] Pilot and session debrief

## 1. Summary

The pilot-debrief catalog bundle lets a developer audit one agent session for workflow friction: guesses at
ambiguous instructions, silent workarounds, skipped or contradicted skills and rules, user corrections and avoidable
exploration. An optional start mode keeps a lightweight observation log so signals survive long sessions and
compaction; the debrief groups findings by root cause and proposes a disposition for each.
`ADR-pilot-debrief-conversation-first` records the inline run, the ignored transient log, the routing of selected
feedback and the exclusion of host transcripts.

## 2. Scope and Boundary

- **In-Scope**: optional start-mode observation, the post-run debrief through four lenses, root-cause grouping,
  proposed dispositions and routing of the feedback the user selects.
- **Out-of-Scope**: runtime projection (`CAP-DIST-agent-projections`), feedback item format and recording (the
  `spec-feedback` skill of devkit-development), sourced research (`CAP-DLV-deep-research`), design exploration
  (`CAP-DLV-design-exploration`) and implementation of fix candidates (the consumer's workflow).
- **Scope Excluded**: host session transcript reading, cross-session analysis, subagent delegation, hooks and
  lifecycle artifacts.

## 3. Business Rules and Policies

1. **Opt-in entry**: WHERE `pilot-debrief:core` is selected, sync MUST deploy one user-only skill without subagents,
   always-loaded guidance or Python commands.
   Test: `bundles/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py`.
2. **Explicit invocation**: The skill MUST run only on explicit user invocation.
   Review: the entry guard and the user-only projection integration test.
3. **Minimal observation**: WHILE start mode is active, the agent MUST add no questions, caution, narration or
   confirmation because of the observation beyond recording its entries. Review only: the start-mode instruction.
4. **Observation entries**: WHILE start mode is active, WHEN the agent guesses at an ambiguous instruction, works
   around a problem without reporting it, skips, abandons or contradicts a skill or rule, receives a user correction,
   meets unexpected tool or workflow friction, or the user flags a moment, the agent MUST record one line for it in
   the run's observation log at the end of that turn or the next natural pause, not in the middle of a step.
   Review only: the start-mode instruction.
5. **Ignored log place**: WHEN start mode begins, the skill MUST write the observation log, headed by its start, in
   a new run directory under `.devkit/transient/pilot-debrief/` only after Git reports that path ignored and
   untracked, and MUST keep the log in conversation otherwise.
   Test: `bundles/devkit-catalog/tests/e2e/bundles/pilot_debrief/test_installed_consumer.py`.
6. **Start notice**: WHEN start mode begins, the agent MUST tell the user the log location, that log writes may ask
   for permission and that a moment can be flagged with a short marker. Review only: the start-mode instruction.
7. **Start mode end**: WHEN the debrief runs, start mode MUST end. Review only: the debrief procedure.
8. **Log preservation**: The skill MUST NOT stage, delete or move an observation log. Review only: the entry procedure.
9. **Log path report**: WHEN the debrief used an observation log, the report MUST name the log's path.
   Review only: the report shape in the skill.
10. **Debrief lenses**: WHEN debriefing, the agent MUST audit the session's visible history, the observation log when
    one exists, the working-tree diff and verification outcomes for skill, rule and protocol adherence, silent
    workarounds and blockers, user corrections, and avoidable exploration or round trips.
    Test: `bundles/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py`.
11. **Stated coverage**: IF earlier turns of the session were compacted, THEN the report MUST state that coverage
    limit, naming the last log entry when a log exists. Review only: the debrief procedure.
12. **Grouped dispositions**: WHEN reporting, the agent MUST group findings by root cause, lead with the groups and
    their proposed dispositions (feedback item, fix candidate or dismissal) and give the evidence after them.
    Review only: the report shape in the skill.
13. **Report authority**: WHEN the debrief finishes, the agent MUST return the report in conversation and change no
    file other than the observation log, record no feedback and commit nothing beyond the dispositions the user
    selects. Test: `bundles/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py`.
14. **Fix candidates shown only**: The debrief MUST present a fix candidate as a proposed change without applying it;
    implementation starts only on a separate user request through the project's own workflow.
    Test: `bundles/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py`.
15. **SDD feedback routing**: WHERE the `spec-feedback` skill is projected in the project and the configured
    development approach is `sdd`, WHEN the user selects a feedback disposition, the agent MUST record it through
    that skill's procedure. Review only: the routing section of the skill.
16. **Other feedback routing**: IF the `spec-feedback` skill is not projected or the configured development approach
    is not `sdd`, THEN WHEN the user selects a feedback disposition, the agent MUST keep it in the report or write it
    to a destination the user explicitly names under that destination's existing format.
    Review only: the routing section of the skill.
17. **No lifecycle artifacts**: The debrief MUST NOT create a proposal, spec, decision record, envelope or approval.
    Review only: the entry procedure.
18. **Evidence privacy**: WHEN logging or reporting, the agent MUST cite evidence only by pointer and short
    paraphrase that excludes secrets, credentials and personal data. Review only: the entry procedure.
19. **Inline debrief**: The skill MUST run inline in the invoking agent without delegating to a subagent.
    Test: `bundles/devkit-catalog/tests/integration/bundles/test_pilot_debrief.py` (no roles or subagent assets).
20. **Independent lifecycle**: WHEN the bundle is removed or reselected, sync MUST preserve observation logs, user
    artifacts and other selected bundles. Test: the integration removal check, with a log file under
    `.devkit/transient/pilot-debrief/`, and
    `bundles/devkit-catalog/tests/e2e/bundles/pilot_debrief/test_installed_consumer.py`.
21. **No transcript evidence**: The debrief MUST NOT read a host session transcript file, even one the user names.
    Review only: the entry procedure.

Rules 3, 4 and 11 are review-only instructions; tests check deployment, projection and instruction text, not model
obedience.

## 4. Interfaces and Data Contracts

Select `uv run devkit add pilot-debrief` or `pilot-debrief:core`, then explicitly invoke `/pilot-debrief start [focus]`
to begin start mode or `/pilot-debrief` to debrief. Registration is `pilot-debrief = "devkit_catalog.pilot_debrief"`.
Dist and catalog suffice without agt, docs or development packages. Selection starts no work and changes no development
approach.

`/pilot-debrief start [focus]` takes up to three focus areas and reads `references/start-mode.md`; any other
invocation runs the debrief. The flag marker is `!pd` at the start of a user message.

The observation log is `.devkit/transient/pilot-debrief/<run>/observations.md`, `<run>` a collision-free
`run-XXXXXX` directory. It is Markdown: a header with the start time, the focus areas and an `Entries:` line, then one
appended line per entry, `- <trigger>: <pointer> - <short paraphrase>`. The user removes it; the skill and sync never
do.

The report returns in conversation in this order: coverage (evidence used, log path, coverage limit), a triage
summary of root-cause groups with one proposed disposition each, the evidence per group, and the request for the
user's selection. No result schema or retained document kind is required.
