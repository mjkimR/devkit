---
id: PROP-skillify-creation-and-learning
title: Create skills from experience or requirements and choose whether they learn
summary: "Let developers combine verified work and requested steps in a repository skill. Ask once at creation whether to include continuous improvement, with learning off by default."
status: reviewing
created_at: 2026-12-30
target_area: behavior/capabilities/distribution/
priority: high
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - bundles/devkit-essential/
    - docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    - docs/direction/intents/distribution/skill-learning.md
  excludes:
    - packages/devkit-docs/
    - docs/direction/decisions/
    - specs/2026-12/20261230-essential-kit-skillify/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-skillify-creation-and-learning] Create skills from experience or requirements and choose whether they learn

**Purpose.** Developers can create a repository skill from work they did, requirements for future work or both.
They choose whether the skill learns after use. A skill that presents an assumption as a tested step or starts
learning without permission would undermine that choice.

## 1. Background & Hypothesis

The completed `SPEC-essential-kit-skillify` (lines 2–5, 16–18) covers capturing work that succeeded.
First capture depends on a verified procedure. Every generated skill reviews its outcome after use
(`CAP-DIST-essential-bundle#first-capture`, lines 373–374, and
`CAP-DIST-essential-bundle#independent-review`, lines 399–400).
The creator skips creation without verified work and includes review even for a routine procedure
(`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-skillify/SKILL.md:25–52`).

A developer may already know what the next run should do without having tried it. A useful procedure
can also be stable enough that the developer wants no automatic follow-up.

## 2. Technical Spike Questions

None. The six cases below can be checked against the generated instructions and observed behavior.

## 3. Proposed Design & Impact

Keep one explicit entry, `/kit-skillify` (`$kit-skillify` on Codex). The input determines which steps have
evidence. The developer independently chooses whether the skill reviews its work for improvements.

| Input | Learning OFF by default | Learning ON by request |
| --- | --- | --- |
| Experience | Capture verified work and its limits. | Capture the same work and review outcomes after checks. |
| Requirements | Describe untested steps and how to verify them. | Keep them unverified until tested and review actual results. |
| Both | Distinguish observed steps from requested additions. | Keep that distinction and review evidence as it becomes available. |

## Acceptance Criteria

### [AC-01] Capture verified work

When a developer invokes the skill during a task, the agent keeps observations in conversation until work
and checks finish. The skill identifies each verified step, its check and the evidence that it passed.
Failed checks and conditional heuristics cannot support an unconditional success claim
(`CAP-DIST-essential-bundle`, lines 364–368).

### [AC-02] Create from requirements alone

Given only a description of the desired procedure, the agent can create the skill without running that
procedure. It distinguishes requested steps from assumptions and marks both unverified. For each, it
states how to check it and what observable result would count as a pass. It reports missing evidence
without inventing results.

### [AC-03] Combine experience and requirements

For example, a developer asks, “Turn what we just did into a skill and add a performance comparison next time.”
The skill preserves the verified work and marks the comparison unverified. It specifies how to run the same
workload against the baseline and candidate. A report showing both measurements under matching conditions
would demonstrate that the comparison ran. It claims no speedup or measured value in advance.

### [AC-04] Ask once when creating a skill

For each new skill, explain automatic review, potential Knowledge additions and proposed changes briefly.
Unless the developer already chose explicitly, ask once whether to include learning and state that OFF is
the default. Recommend ON for heuristics, contextual judgment, trial and error, untested steps or changing
environments. With each ON recommendation, briefly explain why this skill would benefit. Preselecting OFF
never counts as submitted consent. A recommendation, silence or an unclear reply leaves learning OFF.
Honor an explicit ON or OFF without asking again at creation or on subsequent runs.

### [AC-05] Preserve the procedure with learning OFF

With explicit or default OFF, neither creation nor later use triggers automatic review, Knowledge writes
from review or improvement proposals for this skill. In all six cases, generalize only within the repository
and state when heuristics apply. During creation and use, consult relevant Knowledge across permitted topics
before context-dependent choices. Keep required checks in the skill even if lookup fails. Ordinary checks
and review of explicitly requested edits still apply
(`CAP-DIST-essential-bundle`, lines 366–376 and 395–398).

### [AC-06] Review with learning ON

After actual work and checks, the agent reviews once in that session, including when capture and use overlap.
A generated skill can do this without its creator. Within write scope, automatically save and report verified,
nonconflicting Knowledge additions and simple supplements. Verify retrieval and citations. Batch conflicts,
changed judgments and proposed procedure changes for specific approval with evidence, before and after,
and applicable cases. Leave unapproved items untouched. When nothing needs attention, finish quietly
(`global/intent/skill-learning#priority`, lines 23–28, and `CAP-DIST-essential-bundle`, lines 381–418).

### [AC-07] Preserve existing skills and change learning deliberately

Existing skills keep their behavior. A matching skill is reused or extended in place through review,
without a creation prompt, duplicate or change to activation. To turn learning on or off later, obtain
approval to add or remove the review instructions at the owning source. In either direction, apply the
approved edit, sync and check sync in the same session. Verify the changed behavior in a fresh session.
No separate setting is needed
(`CAP-DIST-essential-bundle`, lines 369–370 and 410–418).

### [AC-08] Verify distribution separately from the procedure

For every mode and learning choice, use the same repository's bundle source. Validate the source and preset,
sync, check sync, inspect the receipt and verify fresh use of the projection. A safe fixture can confirm
that a fresh session discovers the skill and loads its instructions without running the real procedure.
This check supplies no evidence that untested steps work. Report readiness separately from the evidence
for each procedure step.
If setup or checks are blocked, report the gap. Neither creation nor learning grants extra setup, write,
execution or publication permissions (`CAP-DIST-essential-bundle`, lines 371–374 and 412–418).

## Non-Goals

- Changing shared Knowledge management or adding a separate learning settings system.
- Migrating existing skills or revising the completed `SPEC-essential-kit-skillify`.

## 4. Lifecycle & Retirement Criteria

Verify all six combinations against a fresh projection, including a requirements-only skill that has never
run. Confirm that changing learning in either direction preserves required checks and each step's evidence.
