---
id: PROP-essential-kit-skillify
title: Turn current work into a repository skill that improves with use
summary: "Add an explicit Essential skill to capture a task in the repository’s own bundle. After later runs, curate verified Knowledge and ask before changing the procedure."
status: reviewing
created_at: 2026-12-30
target_area: behavior/capabilities/distribution/
priority: high
size: L
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - bundles/devkit-essential/
    - docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    - docs/direction/intents/distribution/
  excludes:
    - docs/direction/decisions/
    - packages/devkit-docs/
    - docs/behavior/capabilities/documents/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-essential-kit-skillify] Turn current work into a repository skill that improves with use

**Purpose.** Developers can ask during a task to turn what works into a skill they can use again in that repository.
Later runs should improve the skill without interrupting the work. A skill that silently changes how the next task
runs would leave developers without control over their own procedure.

## 1. Background & Hypothesis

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

## 2. Technical Spike Questions

None. A fresh session can demonstrate whether the repository skill works without its creator.

## 3. Proposed Design & Impact

Add one explicitly invoked skill, `/kit-skillify [focus]` (`$kit-skillify` on Codex). It captures the current
task or the part the developer names. The repository owns the resulting skill and its future changes.
Each generated skill carries its own instructions for reviewing the result once the task and its checks finish.

For example, during a repair a developer asks `/kit-skillify regenerate API fixtures`. The agent finishes the
repair and checks the fixtures. It keeps the regeneration command and comparison step, omits the broken fixture's
name and describes a cache reset only for the stale-cache symptom. On a later run, a test shows that the generator
already clears the cache. The agent presents the evidence and asks whether to remove the reset for that generator
version. Declining leaves the working fixtures and the original procedure intact.

## Acceptance Criteria

The user asked for reusable local skills that learn from verified work while keeping procedure changes under
human control. The skill and topic names below are proposed design choices.

### [AC-01] Explicit entry

Given the default Essential selection, the developer sees no `kit-skillify`.
Selecting `essential:skills` locally or in user-global scope makes it available. Only an explicit invocation
starts capture, even in a repository without `.devkit/`. No preliminary context load is required
(`global/intent/essential-skill-invocation#priority`, `CAP-DIST-essential-bundle#skills-preset`, lines 61–64,
and `CAP-DIST-essential-bundle#self-contained-skills`, lines 111–114).

### [AC-02] Capture during work

When invoked mid-task, the agent keeps visible evidence in the conversation
and continues the task. Only after the work and verification does it finalize the procedure. A matching local
skill is reused or extended in place. The result distinguishes verified steps from conditional heuristics,
generalizes only to supported cases in this repository and omits one-off details and raw logs.

Before deciding which steps apply, the agent searches across permitted Knowledge topics for the task at hand.
It follows relevant links on demand and checks the evidence against local conditions. The generated skill keeps
mandatory checks in its own instructions so a missed lookup cannot remove them.

### [AC-03] Local ownership

Given an existing content bundle, the agent uses its source. Given an empty or
partially configured repository, it guides the developer through only the missing devkit, docs and local
bundle setup within their permissions. Existing edits and settings survive. The agent never edits managed
files or projections directly. It validates the source, syncs, checks sync and confirms a fresh session
can use the skill before reporting it ready (`CAP-DIST-in-repo-bundles`, lines 107–146,
and `guides/install/existing-repository.md:208–235`).

### [AC-04] Independent reuse

In a fresh session without `kit-skillify`, the generated skill directs the agent to search across permitted
Knowledge topics before a choice that depends on local conditions. It follows relevant links and checks
the applicable evidence without requiring a full reading of every topic. After the work and verification,
the agent reviews the outcome once in that session. With no improvement to offer, it asks no follow-up
question and changes no skill or Knowledge.

### [AC-05] Reusable evidence

Given a verified finding, the agent searches all permitted Knowledge topics
with `docs search` and `docs terms`, then checks the matching passages and `docs refs`. It supplements an
existing sense in place even when another topic owns it. Only a novel reusable experience goes in the shared
`skill-learning` topic. The agent cross-links related entries and records the evidence and its limits.
Within write scope it saves unambiguous additions and simple supplements automatically, verifies retrieval
and reports the changes. No entry grants policy authority (`ADR-knowledge-evidence-scope` §4).

### [AC-06] Decisions after work

When removing obsolete steps or combining redundant ones solves the problem, the agent proposes that first.
It proposes an additional guardrail only for a remaining risk.
Any simplification preserves the skill's mandatory checks. When evidence conflicts, a judgment changes or
the agent proposes changing skill behavior, including simplifying it, the developer receives one batch of
proposals. Each shows the evidence, before and after, and which cases justify generalization.
Only approved items change their sources.
In the same session the agent verifies the edits, resyncs changed skills and checks what a fresh reader gets.
Rejecting or deferring any item preserves the completed work and leaves that item unapplied.

### [AC-07] Partial results

If docs support is missing, the agent explains the permitted setup and continues
independent work. If setup, evidence access, writing, sync or verification remains blocked, the report
separates completed work from unverified or unsaved results and names what would unblock them.

## Non-Goals

- Rewriting Knowledge storage, search, evidence rules or project adoption policy.
- Changing `kit-retro` or `kit-polish-skill`.
- Adding external services or a runtime for capturing sessions or improving skills.

## 4. Lifecycle & Retirement Criteria

Keep the creator and the generated skill's review behavior together through verification. A successful first
capture alone cannot demonstrate reuse. The deciding check is a later run without the creator that retains a
verified finding and leaves an unapproved procedure change unapplied.
