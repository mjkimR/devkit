---
id: UC-run-a-maintenance-sweep
title: Run a Maintenance Sweep
summary: "A developer has an AI coding agent sweep selected areas of a repository (CLI surface, refactor, performance, tests, docs drift) by checklist, decides the verified findings in one round and gets the agreed ones routed into the repository's development workflow."
area: governance
primary_actor: Developer
supporting_actors:
  - AI coding agent running the sweep playbook
  - Subagents finding candidates in parallel, where the host supports them
status: active
capabilities:
  - CAP-DIST-context-and-playbooks
  - CAP-DLV-maintenance-sweep
created_at: 2026-12-10
---

# [UC-run-a-maintenance-sweep] Run a Maintenance Sweep

## 1. Goal

- **Goal**: find the accumulated maintenance cost in the areas the developer selects and decide what to do about
  each verified finding, so that agreed improvements enter normal development with their evidence
- **Scope**: the `sweep` playbook of the opt-in `maintenance` catalog bundle, run by an AI coding agent with the
  repository's own tools and development workflow
- **Trigger**: before a release, after substantial growth or on request, the developer invokes the playbook or
  confirms it when `spec` intake offers it
- **Preconditions**: the `maintenance` bundle is installed

## 2. Main Success Scenario

1. The developer invokes the sweep, which loads on demand (`CAP-DIST-context-and-playbooks`).
2. The agent detects which areas apply to the repository, asks for the areas and scope the invocation did not name
   and records the intake with its baseline check (`CAP-DLV-maintenance-sweep`).
3. For each selected area in order, the agent reads its checklist, finds candidates, verifies each at its cited
   location and classifies the survivors by priority (`CAP-DLV-maintenance-sweep`).
4. The agent presents every finding in one decision round, `P1` first; the developer decides each one
   (`CAP-DLV-maintenance-sweep`).
5. The agent routes the agreed findings through the repository's development workflow with their evidence
   requirements (`CAP-DLV-maintenance-sweep`).
6. The agent writes the run report with coverage, findings, decisions, counts and the outcome
   (`CAP-DLV-maintenance-sweep`).

## 3. Extensions

- **3a.** An area yields no verified finding: the report names its coverage and gaps; resumes at step 3 for the next
  area.
- **4a.** The developer leaves a finding unanswered: it stays pending with nothing applied; resumes at step 5.
- **4b.** The run is unattended: the agent stops at the decision round with nothing applied; the use case ends.
- **5a.** HEAD or a relevant dirty path moved since intake: the agent revalidates the evidence and returns a finding
  whose intent shifted to the decision round; resumes at step 4.

## 4. Postconditions

- **Success guarantee**: every presented finding has a decision or is pending, every agreed finding has a routed
  destination, and the report records coverage and counts.
- **Minimal guarantee**: no source change is made by the sweep itself.

## 5. Acceptance Criteria (Given / When / Then)

### Scenario 1: Agreed findings are routed
- **Covers**: main success scenario
- **Given**: the `maintenance` bundle is installed and the developer selects the refactor and docs drift areas
- **When**: the developer approves two findings in the decision round
- **Then**: both are routed through the development workflow and the report outcome is `routed`

### Scenario 2: Unattended run
- **Covers**: 4b
- **Given**: a scheduled trigger names the sweep and no developer answers
- **When**: the agent reaches the decision round
- **Then**: it stops with nothing applied and the report outcome is `stopped at decision round`
