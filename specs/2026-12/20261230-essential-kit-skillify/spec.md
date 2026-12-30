---
id: SPEC-essential-kit-skillify
title: Turn current work into a repository skill that improves with use
summary: Add an explicit Essential skill to capture a task in the repository’s own bundle. After later runs, curate verified Knowledge and ask before changing the procedure.
status: planned
created: 2026-12-30
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-essential-kit-skillify] Turn current work into a repository skill that improves with use

## 1. Problem Statement & Motivation

Handed off from proposal PROP-essential-kit-skillify on 2026-12-30.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261230-essential-kit-skillify`
- Target Docs Blueprint: `PROP-essential-kit-skillify-target` (Living Spec targets for this plan and reconcile.md)

**Purpose.** Developers can ask during a task to turn what works into a skill they can use again in that repository.
Later runs should improve the skill without interrupting the work. A skill that silently changes how the next task
runs would leave developers without control over their own procedure.

### 1. Background & Hypothesis

A developer who discovers a repeatable fix has to carry it from the conversation into a maintained procedure.
`kit-retro` stops at recommendations and writes no files
(`CAP-DIST-essential-bundle#task-retrospective`, lines 193–198).
A repository can already distribute its own skills by editing a local bundle and syncing it
(`CAP-DIST-in-repo-bundles`, lines 107–146).

The gap is deciding what a later run can safely reuse. A verified observation can help the next developer
without making a workaround mandatory. Knowledge already accepts internal evidence, keeps one explanation
per sense and separates evidence from project adoption (`ADR-knowledge-evidence-scope`, lines 23–38,
and `CAP-DOCS-documentation-ownership#knowledge-senses` and
`CAP-DOCS-documentation-ownership#adoption-boundary`, lines 158–164).

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Turn current work into a repository skill that improves with use so that system capabilities are extended.

## 3. Non-Goals

- Extracting common agent guidance, granting general write authority or changing other workflows.
- Rewriting Knowledge storage, search, evidence rules or project adoption policy.
- Changing `kit-retro` or `kit-polish-skill`.
- Adding external services or a runtime for capturing sessions or improving skills.

## 4. Acceptance Criteria & Behavioral Contracts

Read the user's choices in Planning decisions and the draft `global/intent/skill-learning` in the blueprint
before changing [AC-02] through [AC-08]. The user set no cost bound. Skill and topic names are design choices.

### [AC-01] Explicit entry

Given only the default Essential selection and no global copy, the developer sees no `kit-skillify`.
Selecting `essential:skills` locally or in user-global scope makes it available. Only an explicit invocation
starts capture, even in a repository without `.devkit/`. No preliminary context load is required
(`global/intent/essential-skill-invocation#priority`, `CAP-DIST-essential-bundle#skills-preset`, lines 61–64,
and `CAP-DIST-essential-bundle#self-contained-skills`, lines 111–114).
Check the projected invocation policy and explicit trigger. Follow `CAP-DIST-essential-bundle` §4 for a
same-name user-global copy. Selection alone starts no work.

### [AC-02] Capture during work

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

In a fresh session with neither the original conversation nor `kit-skillify`, the generated skill directs the agent
to search across permitted Knowledge topics before a choice that depends on local conditions. It follows relevant links and checks
the applicable evidence without requiring a full reading of every topic. After the work and verification,
the agent reviews the outcome once in that session. With no improvement to offer, it asks no follow-up
question and changes no skill or Knowledge. Test with an applicable unlinked finding and a similarly named
finding under incompatible conditions. Observe which action the agent chooses and which checks it runs.

### [AC-05] Reusable evidence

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

If docs support is missing, the agent explains the permitted setup and continues
independent work. If setup, evidence access, writing, sync or verification remains blocked, the report
separates completed work from unverified or unsaved results and names what would unblock them.
A failed lookup cannot establish novelty. A failed task check cannot support a success claim. Preserve unrelated
edits and the main result even when an approved change fails to sync. Report any saved source separately from
the still-unverified projection. A retry checks current sources first.

### [AC-08] Knowledge management independent of Skillify

As a review exercise, give a different workflow the same finding, evidence and permissions. Change its
trigger and destination for new findings. The criteria in [AC-05] still identify the same existing sense,
classify the same addition or conflict and require both checks after writing. With read-only access they
yield a candidate and no edit. The criteria alone select no topic for new experience, start no reflection,
impose no session timing and confer no authority to change a procedure.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

None. A fresh session can demonstrate whether the repository skill works without its creator.

### 3. Proposed Design & Impact

Add one explicitly invoked skill, `/kit-skillify [focus]` (`$kit-skillify` on Codex). It captures the current
task or the part the developer names. The repository owns the resulting skill and its future changes.
Each generated skill carries its own instructions for reviewing the result once the task and its checks finish.

For example, during a repair a developer asks `/kit-skillify regenerate API fixtures`. The agent finishes the
repair and checks the fixtures. It keeps the regeneration command and comparison step, omits the broken fixture's
name and describes a cache reset only for the stale-cache symptom. On a later run, a test shows that the generator
already clears the cache. The agent presents the evidence and asks whether to remove the reset for that generator
version. Declining leaves the working fixtures and the original procedure intact.

#### Knowledge management

Use the installed `knowledge-usage` and `knowledge-writing` instructions for discovery, evidence, sense
identity, updates and verification. They already cover internal and external sources. Given a question or
observation, search across permitted topics, follow applicable findings and inspect their supporting passages.
Reuse an existing explanation. Add a new one only for a distinct, verified, reusable sense.

The proposed policy distinguishes what can be saved from what needs judgment. With authority to record
additions, save and report nonconflicting evidence automatically. Leave conflicting evidence and revised
judgments for review. Check that readers can both find the result and cite its exact address. These criteria
supply no permission to write and no decision to adopt a finding.

#### Skillify behavior

During capture and execution, consult Knowledge before choices the procedure and project leave open.
After the main work and checks, review the experience once. Apply the criteria above within the current
write scope. Use the repository's `skill-learning` topic for novel experience only. Bring conflicts and
changed judgments to the developer together with proposed procedure changes. An observation can justify a
proposal. Only an approved procedure change can alter a required action on later runs.

#### Planning decisions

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

### 4. Lifecycle & Retirement Criteria

Keep the creator and the generated skill's review behavior together through verification. A successful first
capture alone cannot demonstrate reuse. The deciding check is a later run without the creator that retains a
verified finding and leaves an unapproved procedure change unapplied.

