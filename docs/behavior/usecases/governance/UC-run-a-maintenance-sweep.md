---
id: UC-run-a-maintenance-sweep
title: Run a Maintenance Sweep
summary: "A developer sees coverage gaps before deciding verified findings in one code sweep round. The report distinguishes incomplete work from pending decisions and leaves application to the developer."
area: governance
primary_actor: Developer
supporting_actors:
  - AI coding agent running the kit-code-sweep skill
  - Subagents finding candidates in parallel, where the host supports them
status: active
capabilities:
  - CAP-DLV-maintenance-sweep
  - CAP-DIST-essential-bundle
created_at: 2026-12-10
---

# [UC-run-a-maintenance-sweep] Run a Maintenance Sweep

## 1. Goal

- **Goal**: find the accumulated maintenance cost in the areas the developer selects and decide what to do about
  each verified finding, so that the developer can apply agreed improvements with their evidence
- **Scope**: the `kit-code-sweep` skill of the `essential` bundle's `skills` preset, run by an AI coding agent with the
  repository's own tools; applying agreed findings stays with the developer
- **Trigger**: before a release, after substantial growth, on request or after an agent offers it, the developer
  invokes `/kit-code-sweep`
- **Preconditions**: the project selects `essential:skills`, so the `kit-code-sweep` skill is projected, and no
  user-global `kit-code-sweep` skill shadows it unless the user accepts that (`CAP-DIST-essential-bundle`)

## 2. Main Success Scenario

1. The developer invokes the `kit-code-sweep` skill (`CAP-DLV-maintenance-sweep`).
2. The agent confirms applicable areas and scope with the developer and plans the selected paths,
   checklist groups and shared evidence against intake (`CAP-DLV-maintenance-sweep`).
3. In each selected area the agent checks batches and shared evidence for cross-module claims, verifies
   candidates at every cited location and prioritizes findings (`CAP-DLV-maintenance-sweep`).
4. The developer sees the reconciled coverage gaps before deciding verified findings in one round,
   `P1` first (`CAP-DLV-maintenance-sweep`).
5. The agent checks evidence freshness, reports coverage separately from decisions and lists the minor
   findings that needed no decision, leaving all application to the developer (`CAP-DLV-maintenance-sweep`).

## 3. Extensions

- **2a.** Safe temporary storage is unavailable. The agent discloses inline planning and records any
  lost evidence as a gap. Resume at step 3.
- **2b.** No developer answers an intake question. If the areas, scope or a needed report path is open, the agent names
  the missing items and writes nothing. The use case ends. Otherwise it records what it left out and resumes at step 3.
- **3a.** No finding needs presentation across the selected areas. The agent reconciles coverage and
  reports `decided` with zero pending. Resume at step 5.
- **3b.** A candidate concerns a managed or projected agent file. The agent leaves the file unchanged
  and states the finding against its source bundle or `devkit override`. Resume at step 3.
- **3c.** A batch, applicable check or comparison is incomplete. The agent finishes what it can and
  names remaining scope and reasons. Resume at step 4 for any findings or follow 3a.
- **4a.** The developer answers only some findings. The others stay pending under `partially decided`.
  Resume at step 5.
- **4b.** No developer answers the presented findings. The agent leaves them pending under
  `stopped at decision round`. Resume at step 5 to finish the report without applying anything.
- **5a.** Evidence has changed since presentation. The agent flags stale findings for revalidation and
  records affected coverage as a gap while retaining decisions. Resume at step 5.
- **5b.** The checkout differs from intake beyond the report. The agent reports the unmet check and
  preserves concurrent edits. Resume at step 5.

## 4. Postconditions

- **Success guarantee**: The report accounts for reviewed scope and gaps even with no pending decisions.
  Every presented finding has a decision or remains pending. Agreed changes stay with the developer.
- **Minimal guarantee**: no source change is made by the sweep itself.

## 5. Acceptance Criteria (Given / When / Then)

### Scenario 1: Every finding is decided
- **Covers**: main success scenario
- **Given**: the `kit-code-sweep` skill is projected and the developer selects the cleanup and docs drift areas
- **When**: the developer decides both findings the decision round presents
- **Then**: both decisions are recorded, the skill applies neither, and the report outcome is `decided`

### Scenario 2: A finding stays pending
- **Covers**: 4a
- **Given**: the decision round presents two findings
- **When**: the developer decides one and leaves the other unanswered
- **Then**: the unanswered finding stays pending with nothing applied and the report outcome is `partially decided`

### Scenario 3: No answer to the decision round
- **Covers**: 4b
- **Given**: the developer invoked the sweep and no developer answers its decision round
- **When**: the agent reaches the decision round
- **Then**: it stops with nothing applied and the report outcome is `stopped at decision round`

### Scenario 4: Managed files stay read-only
- **Covers**: 3b
- **Given**: a repository with `.devkit/` whose projected agent file holds stale text
- **When**: the docs drift area reports it
- **Then**: the file is unchanged and the finding names the source bundle or `devkit override` as the place to change

### Scenario 5: A decided sweep with missing measurements
- **Covers**: 3c
- **Given**: the agent inspected performance statically and the developer decided every presented finding
- **When**: the developer reads the report
- **Then**: measurement remains a gap with zero decisions pending and no measured cost claim

### Scenario 6: A default differs across locally clean batches
- **Covers**: main success scenario
- **Given**: one batch documents a timeout that another batch implements differently
- **When**: the reviewer and main agent confirm both locations and the misleading guidance
- **Then**: the developer sees one cross-batch finding

### Scenario 7: Inline planning on an unattended run
- **Covers**: 2a, 3c, 4b
- **Given**: temporary storage is unavailable and one batch remains unfinished
- **When**: nobody answers the presented findings
- **Then**: the report names the fallback, unfinished scope and pending findings under `stopped at decision round`

### Scenario 8: No finding needs a decision
- **Covers**: 3a
- **Given**: the only area has no verified findings
- **When**: the agent reconciles its checks
- **Then**: the report shows coverage and gaps with `decided` and zero pending

### Scenario 9: An edit reverses while the developer decides
- **Covers**: 5a
- **Given**: the agent rechecked a changed default before presentation
- **When**: the file returns to its intake content during the decision
- **Then**: the decision stands but its evidence needs revalidation and coverage has a gap

### Scenario 10: Rechecked evidence remains current
- **Covers**: 5b
- **Given**: the agent rechecked an edit before presentation
- **When**: the edit remains at exit
- **Then**: the checkout check fails independently of the current finding and the edit is preserved

### Scenario 11: Nobody selects the areas
- **Covers**: 2b
- **Given**: an unattended run whose invocation names no area
- **When**: nobody answers the intake
- **Then**: the run ends, its final message names the areas as missing and no report exists

### Scenario 12: Nobody names the test command
- **Covers**: 2b
- **Given**: an unattended run with the tests area, a scope and a report path, in a repository without a documented test
  command
- **When**: nobody answers the intake
- **Then**: the sweep continues, and the report records the test runs as `not_run` with a coverage gap
