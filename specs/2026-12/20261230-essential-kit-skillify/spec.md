---
id: SPEC-essential-kit-skillify
title: Turn current work into a repository skill that improves with use
summary: Add an explicit Essential skill to capture a task in the repository’s own bundle. After later runs, curate verified Knowledge and ask before changing the procedure.
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-essential-kit-skillify] Turn current work into a repository skill that improves with use

## 1. Problem Statement & Motivation

**Purpose.** Developers can ask during a task to turn what works into a skill they can use again in that repository.
Later runs should improve the skill without interrupting the work. A skill that silently changes how the next task
runs would leave developers without control over their own procedure.

The existing retrospective ends at advice. A local content bundle can carry the procedure. The developer
needs to control how later evidence affects it. See the [Planning comparison](../../../docs/reference/materials/2026-12/20261230-essential-kit-skillify/skill-capture.md).

## 2. User Stories

- **US-1**: As a developer mid-repair, I want to capture the working steps without interrupting the repair.
- **US-2**: As the next developer, I want applicable evidence and the team's required checks even without the creator.
- **US-3**: As the maintainer, I want new evidence saved once and a single decision on each proposed behavior change.

## 3. Non-Goals

Scope excluded

- Extracting common agent guidance, granting general write authority or changing other workflows.
- Rewriting Knowledge storage, search, evidence rules or project adoption policy.
- Changing `kit-retro` or `kit-polish-skill`.
- Adding external services or a runtime for capturing sessions or improving skills.

## 4. Acceptance Criteria & Behavioral Contracts

For AC-02 through AC-08 read §5 and the Priority of global/intent/skill-learning in
`PROP-essential-kit-skillify-target`. No cost bound was set. Names and wording remain design choices.

### [AC-01] Explicit entry

Given the default selection with no global copy,
When the developer selects `essential:skills` locally or globally,
Then the host gains exactly one explicit `/kit-skillify [focus]` (`$kit-skillify [focus]` on Codex).

Given only the default Essential selection and no global copy, the developer sees no `kit-skillify`.
Selecting `essential:skills` locally or in user-global scope makes it available. Only an explicit invocation
starts capture, even in a repository without `.devkit/`. No preliminary context load is required
(`global/intent/essential-skill-invocation#priority`, `CAP-DIST-essential-bundle#skills-preset`, lines 61–64,
and `CAP-DIST-essential-bundle#self-contained-skills`, lines 111–114).
Check the projected invocation policy and explicit trigger. Follow `CAP-DIST-essential-bundle` §4 for a
same-name user-global copy. Selection alone starts no work.

### [AC-02] Capture during work

Given an active repair,
When the developer invokes capture with an optional focus,
Then the agent saves no skill before checks and reuses or creates one procedure for the requested task.

When invoked mid-task, the agent keeps visible evidence in the conversation
and continues the task. Only after the work and verification does it finalize the procedure. For a matching local skill,
reuse its source and include any proposed extension in [AC-06]. With no matching skill, write the requested
first version within scope after checking its name, provider and destination. The result distinguishes
verified steps from conditional heuristics. Generalize only to supported cases in this repository.
Omit one-off details, sensitive data and raw logs. Inspect the result for its trigger, inputs, steps,
conditional branches, mandatory checks and success criteria. Unsupported steps stay out.

Before deciding which steps apply, the agent uses [AC-05] to search across permitted Knowledge topics for the task at hand.
It follows relevant links on demand and checks the evidence against local conditions. The generated skill keeps
mandatory checks in its own instructions so a missed lookup cannot remove them.

### [AC-03] Local ownership

Given an empty, partial or configured repository,
When the agent distributes the skill,
Then it reports readiness only for a verified local projection.

Given an existing content bundle, the agent uses its source. Given an empty or
partially configured repository, it guides the developer through only the missing devkit, docs and local
bundle setup within their permissions. Existing edits and settings survive. The agent never edits managed
files or projections directly. It validates the source, syncs, checks sync and confirms a fresh session
can use the skill before reporting it ready (`CAP-DIST-in-repo-bundles`, lines 107–146,
and `guides/install/existing-repository.md:208–235`).
Check the selected preset and the actual host copy. A successful source preview cannot establish either.
Keep the existing distribution and workflow choices (`global/intent/standalone-distribution#priority`).
A global creator still writes only to the repository.

### [AC-04] Independent reuse

Given a fresh session with only the generated skill,
When the developer requests the same task,
Then applicable evidence informs open choices and all required checks run.

In a fresh session with neither the original conversation nor `kit-skillify`, the generated skill directs the agent
to search across permitted Knowledge topics before a choice that depends on local conditions. It follows relevant links and checks
the applicable evidence without requiring a full reading of every topic. After the work and verification,
the agent reviews the outcome once in that session. With no improvement to offer, it asks no follow-up
question and changes no skill or Knowledge. Test with an applicable unlinked finding and a similarly named
finding under incompatible conditions. Observe which action the agent chooses and which checks it runs.

### [AC-05] Reusable evidence

Given a finding and the caller’s permissions,
When the agent evaluates it,
Then it keeps one explanation per sense and verifies both retrieval and citation after edits.

Given a verified finding, the agent searches all permitted Knowledge topics
with `docs search` and `docs terms`, then checks the matching passages and `docs refs`. It supplements an
existing sense in place even when another topic owns it. Before creating a page or glossary entry, check
that no existing sense covers the finding. The agent cross-links related entries and records the evidence and its limits.
Within write scope it saves verified, nonconflicting additions and simple supplements automatically
and reports the changes. A simple supplement adds evidence or a separately verified case while retaining
every existing claim, limit and action. A repeat of the same evidence makes no edit. If sources conflict
or a judgment would change, return the affected claim and evidence for review without applying the change.
No entry grants policy authority
(`ADR-knowledge-evidence-scope` §4 and `global/intent/docs-knowledge#priority`).

Check the supporting passage per `CAP-DOCS-document-model#evidence-coverage` and §3.2. For a local trial,
cite an existing material or retain a minimal non-sensitive observation in Materials when authorized.
Record the conditions, revision, check and result. A conversation alone cannot serve as the evidence row.
If the source cannot be retained or cited, report a candidate. Do not publish it as verified Knowledge.

After an edit, repeat the search with different wording and follow the result back to the evidence.
Separately, resolve and open the exact page ID or glossary entry address and verify affected incoming
references. A search hit on the parent page cannot prove an entry key still works. A new finding can
have zero incoming references.

### [AC-06] Decisions after work

Given completed work and checks,
When the agent reviews the result,
Then it asks at most once about changes and applies only current, approved items.

Only novel, reusable experience from capture or execution goes to the shared `skill-learning` topic.
After the main work and checks, review the outcome once in the same session.
When removing obsolete steps or combining redundant ones solves the problem, the agent proposes that first.
It proposes an additional guardrail only for a remaining risk.
Any simplification preserves the skill's mandatory checks. When evidence conflicts, a judgment changes or
the agent proposes changing skill behavior, including simplifying it, the developer receives one batch of
proposals. Each shows the evidence, before and after, and which cases justify generalization.
The batch makes clear which items the developer can accept independently. Only approved items change their
sources. Recheck affected sources before writing. A stale proposal or an approval that depends on a declined
item stays unapplied. Report the reason without starting another review round.
In the same session the agent verifies the edits, resyncs changed skills and checks what a fresh reader gets.
Rejecting or deferring any item preserves the completed work and leaves that item unapplied.
Repeat the stale-cache case in a fresh session after declining the removal. Even with the finding available,
the agent performs the prescribed reset and fixture comparison. Verify the actions and the unchanged procedure.

### [AC-07] Partial results

Given a blocked operation,
When other work can proceed,
Then the agent preserves completed work and names every gap and recovery step.

If docs support is missing, the agent explains the permitted setup and continues
independent work. If setup, evidence access, writing, sync or verification remains blocked, the report
separates completed work from unverified or unsaved results and names what would unblock them.
A failed lookup cannot establish novelty. A failed task check cannot support a success claim. Preserve unrelated
edits and the main result even when an approved change fails to sync. Report any saved source separately from
the still-unverified projection. A retry checks current sources first.

### [AC-08] Knowledge management independent of Skillify

Given another workflow with the same evidence and permissions,
When its trigger and destination differ,
Then the same criteria govern evidence and leave procedure authority with that workflow.

As a review exercise, give a different workflow the same finding, evidence and permissions. Change its
trigger and destination for new findings. The criteria in [AC-05] still identify the same existing sense,
classify the same addition or conflict and require both checks after writing. With read-only access they
yield a candidate and no edit. The criteria alone select no topic for new experience, start no reflection,
impose no session timing and confer no authority to change a procedure.

## 5. Planning decisions

- The user chose an explicit Essential entry and one repository-owned procedure that works without the creator.
  Keep capture and later reuse in one feature. The first task supplies the evidence for the second.
  Use `kit-skillify` for the Essential entry. Name the output for its repository task and check for name collisions.
- The invocation asks for a first capture within existing permissions. It authorizes no replacement of an existing
  skill, change in activation or expansion of write access. Default a newly created local skill to explicit use
  so merely selecting the provider cannot start its procedure. Preserve existing triggers when reusing a skill.
- The user asked to keep Knowledge management independent of the workflow that supplies the question,
  timing, context and permissions. Keep these responsibilities distinct in the skill text. Another workflow
  could apply the same criteria without inheriting this skill's trigger, topic or procedure review.
  Any extraction into common agent guidance is separate work.
- The user chose automatic, reported evidence additions and one decision round for behavior changes after work.
  Apply that distinction during capture and on subsequent runs. A tool permission or setup decision remains separate.
  Keep no separate learning log between runs. The repository sources hold everything a later invocation needs.
- The comparison in [Planning evidence](../../../docs/reference/materials/2026-12/20261230-essential-kit-skillify/skill-capture.md) favors carrying the review instructions in the
  generated skill. Each skill can evolve independently. Future creator changes leave existing procedures intact.
