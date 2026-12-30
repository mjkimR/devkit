---
id: SPEC-skillify-creation-and-learning
title: Create skills from experience or requirements and choose whether they learn
summary: Let developers combine verified work and requested steps in a repository skill. Ask once at creation whether to include continuous improvement, with learning off by default.
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-skillify-creation-and-learning] Create skills from experience or requirements and choose whether they learn

## 1. Problem Statement & Motivation

**Purpose.** Developers can create a repository skill from work they did, requirements for future work or both.
They choose whether the skill learns after use. A skill that presents an assumption as a tested step or starts
learning without permission would undermine that choice.

Handed off from proposal PROP-skillify-creation-and-learning on 2026-12-30.
- **Preserved Materials**: `docs/reference/materials/2026-12/20261230-skillify-creation-and-learning`
- Target Docs Blueprint: `PROP-skillify-creation-and-learning-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

The completed `SPEC-essential-kit-skillify` covers capturing work that succeeded.
`CAP-DIST-essential-bundle#first-capture` requires a verified procedure.
`CAP-DIST-essential-bundle#independent-review` requires every generated skill to review its outcome.
In `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-skillify/SKILL.md:25–52`,
the creator skips creation without verified work and copies the review into every new skill.

A developer may know what the next run should do without having tried it. A stable procedure may also
need no automatic follow-up.

## 2. User Stories

- **US-1** As a developer, I want to combine demonstrated steps with future requirements and see what remains untested.
- **US-2** As a maintainer, I want to choose once whether a skill reviews its work and change that choice by editing its source.

## 3. Non-Goals

**Scope Excluded**

- Changing shared Knowledge management or adding a separate learning settings system.
- Migrating existing skills or revising the completed `SPEC-essential-kit-skillify`.

## 4. Acceptance Criteria & Behavioral Contracts

For each case, read the user's combined Skillify request as captured in the Intent draft in
`PROP-skillify-creation-and-learning-target` §3 alongside the original clauses below.
The change applies to new skills on delivery. No cost bound was stated. Wording, file layout within
the skill and choice of safe fixtures remain open.

### [AC-01] Capture verified work

Given verified work,
When capturing the current focus,
Then preserve each observed result and reject unsupported success.

When a developer invokes the creator during a task, keep observations in conversation and finish the
work and checks before asking about learning or saving the skill. An explicit choice supplied earlier
still counts. Preserve the current task or named focus. Describe each verified step with its conditions,
check and observed passing result. Limit heuristics to cases they support. Exclude sensitive data and
one-off details. A failed or missing check cannot establish success. With neither verified work nor a
description of the desired procedure, report what is missing without creating a skill.
See `CAP-DIST-essential-bundle#capture-timing` and `CAP-DIST-essential-bundle#repository-procedure`.

### [AC-02] Create from requirements alone

Given requirements alone,
When designing a new procedure,
Then describe how to verify each step without running it.

Given only a description of the desired procedure, create the skill without requiring a previous task
or performing the proposed work. Distinguish requested steps from inferred assumptions and mark both
unverified. Give each one a verification method and an observable passing result. Keep any missing
prerequisite visible. Neither a relevant finding nor a successful sync establishes that a step worked.
This extends `CAP-DIST-essential-bundle#first-capture`.

### [AC-03] Combine experience and requirements

Given verified regeneration and a requested comparison,
When combining them,
Then keep separate evidence for both.

When a developer asks to capture fixture regeneration and add a performance comparison next time,
preserve the observed regeneration check and its result. Apply AC-02 to each addition. For example,
time the baseline and candidate on the same workload under matching conditions. A report showing both
measurements under those conditions would establish that the comparison ran. Claim no speedup in advance.
An authorized later run supports only the steps and conditions its checks demonstrate. Changing the saved
procedure or its evidence labels still requires approval under `CAP-DIST-essential-bundle#approval`.

### [AC-04] Ask once when creating a skill

Given an available new destination,
When saving a skill,
Then ask once or zero times for a prior choice.

First check for a matching local skill by purpose and trigger, including unselected sources (AC-07).
For a new skill, check the destination and applicable permissions. Before writing, unless the developer
already chose for that skill, ask once whether to include learning. Explain automatic review, possible
Knowledge additions and proposals, and state that OFF is the default. If heuristics, contextual judgment,
trial and error, unverified steps or changing conditions make review useful, recommend ON with a short
reason specific to the skill. For example, later runs could expose when a cache reset helps.

Give the developer an opportunity to answer. Only an explicit ON enables learning. A recommendation,
silence or an unclear response leaves it OFF. Honor an explicit ON or OFF without another prompt,
including on a setup retry. Count prompts separately for each new skill. Verify that ordinary use asks
none. Keep explicit invocation under `global/intent/essential-skill-invocation#priority`.

### [AC-05] Preserve the procedure with learning OFF

Given default or explicit OFF,
When creating or using the skill,
Then perform zero automatic reviews, writes or proposals.

In every combination, generalize to supported repository cases only. At creation and use, consult relevant
Knowledge across permitted topics, including unlinked findings, before context-dependent choices.
Lookup is read-only. Apply findings within existing discretion. Keep mandatory checks in the procedure
and run them even when lookup fails, reporting the gap. See `CAP-DIST-essential-bundle#active-use`,
`CAP-DIST-essential-bundle#procedure-authority` and `CAP-DIST-essential-bundle#required-checks`.

With explicit or default OFF, omit the review instructions and any link that would invoke them.
At capture and later use, verify zero automatic reviews, Knowledge writes from review and improvement
proposals for this skill, even with write access. Preserve ordinary verification, requested maintenance
and unrelated workflow obligations.

### [AC-06] Review with learning ON

Given explicit ON,
When finishing actual work and checks,
Then review once and separate supplements from decisions.

After actual work and checks, review once in the same session. Combine overlapping capture and use.
A fresh run relies on the generated skill alone. With requirements alone, defer review until actual use.
A failed check can expose a problem but cannot support a success claim.

Keep the Knowledge criteria independent of the caller. With scoped write authority, automatically save
and report verified, nonconflicting additions and simple supplements. Update a matching sense in place.
Use `skill-learning` only for a novel experience. Check retrieval and exact citations. Report missing
authority or evidence without writing. See `ADR-knowledge-evidence-scope` §4 and
`CAP-DIST-essential-bundle#automatic-additions`.

For conflicts, changed judgments and procedure changes, including simplifications, seek specific approval
in one batch with evidence, before and after, applicable cases and dependencies. Apply only approved, still-current
items with all prerequisites satisfied. Leave declined or deferred items and their dependents untouched.
Keep repeated evidence alone quiet. Verify both a supplement and a declined reset removal against
`global/intent/skill-learning#priority` and `CAP-DIST-essential-bundle#review-batch`.

### [AC-07] Preserve existing skills and change learning deliberately

Given a matching skill,
When reusing it or requesting a switch,
Then preserve it except for approved changes.

Upgrading the creator leaves existing skills unchanged. On a match, preserve activation and current
review behavior. Neither start the skill nor ask the creation question. Reuse its source or offer an
extension in place, including any requested additions with AC-02 evidence. No duplicate on refusal.
For an existing run, honor its review instructions once. Combine any extension with a review already due.
See `CAP-DIST-essential-bundle#reuse` and `CAP-DIST-essential-bundle#independent-review`.

For a deliberate switch in either direction, apply only an approved, still-current addition or removal
of review instructions at the owning source. Preserve lookup, checks, step evidence and unrelated edits.
Repeat AC-08 in the same session and confirm the changed behavior on a fresh invocation.
A refusal leaves the original source intact. See `CAP-DIST-essential-bundle#source-edits`.

### [AC-08] Verify distribution separately from the procedure

Given a new or changed skill,
When checking its distribution,
Then report it separately from work evidence.

For every combination use the same repository's bundle source, even with a global creator. Validate the
source and selected preset, sync, check sync and compare the receipt and projected files. Confirm that a
fresh reader without the creator or prior conversation can explicitly invoke the skill and follow local
references. Use a safe, authorized fixture to exercise applicable checks and an unaffected case. If only
loading is safe, report loading separately and name the checks still unverified. No fixture establishes
that an untried real step worked.

Report saved changes and distribution checks separately from per-step evidence. If setup or sync is
blocked, identify the missing permission or check, preserve saved work and recheck sources before retry.
Neither creation nor learning grants setup, replacement, execution or publication rights beyond existing
scope. See `CAP-DIST-essential-bundle#repository-setup`, `CAP-DIST-essential-bundle#skill-verification`
and `CAP-DIST-essential-bundle#report`.
