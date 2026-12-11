---
id: UC-run-a-maintenance-sweep
title: Run a Maintenance Sweep
summary: "A developer invokes the code-sweep skill to have an AI coding agent sweep selected areas of a repository by checklist and decides the verified findings in one round; the run ends at the decisions and its report, and the developer applies agreed findings in their own way."
area: governance
primary_actor: Developer
supporting_actors:
  - AI coding agent running the code-sweep skill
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
- **Scope**: the `code-sweep` skill of the `essential` bundle's `skills` preset, run by an AI coding agent with the
  repository's own tools; applying agreed findings stays with the developer
- **Trigger**: before a release, after substantial growth, on request or after an agent offers it, the developer
  invokes `/code-sweep`
- **Preconditions**: the project selects `essential:skills`, so the `code-sweep` skill is projected; projects are not
  told to select it before the `PROP-dispatch-package` cutover (`CAP-DIST-essential-bundle`)

## 2. Main Success Scenario

1. The developer invokes the `code-sweep` skill (`CAP-DLV-maintenance-sweep`).
2. The agent detects which areas apply to the repository, asks for the areas and scope the invocation did not name
   and records the intake with its baseline check (`CAP-DLV-maintenance-sweep`).
3. For each selected area in order, the agent reads its checklist, finds candidates, verifies each at its cited
   location and classifies the survivors by priority (`CAP-DLV-maintenance-sweep`).
4. The agent presents every finding in one decision round, `P1` first; the developer decides each one
   (`CAP-DLV-maintenance-sweep`).
5. The agent writes the run report with coverage, findings, decisions, counts and the outcome, and ends the run
   with nothing applied; agreed findings are left to the developer (`CAP-DLV-maintenance-sweep`).

## 3. Extensions

- **3a.** An area yields no verified finding: the report names its coverage and gaps; resumes at step 3 for the next
  area.
- **3b.** The repository has `.devkit/` and a candidate concerns a managed or projected agent file: the agent leaves
  the file unchanged and states the finding against its source bundle or `devkit override`; resumes at step 3.
- **4a.** The developer leaves a finding unanswered: it stays pending with nothing applied and the report outcome is
  `partially decided`; resumes at step 5.
- **4b.** No developer answers the decision round: the agent stops there with nothing applied and the report outcome
  is `stopped at decision round`; the use case ends.
- **5a.** HEAD or a cited dirty path moved since intake: the agent marks the findings whose cited paths changed as
  needing revalidation in the report; resumes at step 5.

## 4. Postconditions

- **Success guarantee**: every presented finding has a recorded decision or is pending, and the report records
  coverage, counts and the outcome; agreed findings are left to the developer.
- **Minimal guarantee**: no source change is made by the sweep itself.

## 5. Acceptance Criteria (Given / When / Then)

### Scenario 1: Every finding is decided
- **Covers**: main success scenario
- **Given**: the `code-sweep` skill is projected and the developer selects the cleanup and docs drift areas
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
