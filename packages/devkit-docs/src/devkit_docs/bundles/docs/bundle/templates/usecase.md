---
id: UC-<slug>
title: Use Case Title (the goal as a verb phrase, e.g., Integrate a Verified Branch)
summary: "One or two English sentences: which actor achieves what goal through this use case"   # required, English; quote it, it may contain ": "
area: <area>              # Must match parent directory docs/usecases/<area>/
primary_actor: <role>     # actor pursuing the goal, e.g., AI coding agent, operator or reviewer
supporting_actors: []     # actors the system calls on during the use case: subagents, a human approver, external systems
status: planned  # planned | active | retired
capabilities:
  - CAP-<AREA>-<slug>
---

# [UC-<slug>] Use Case Title

## 1. Goal

- **Goal**: <!-- the independent goal the primary actor pursues -->, so that <!-- the value it gives the actor -->
- **Scope**: <!-- the system under discussion: a command group, a workflow, a package -->
- **Trigger**: <!-- the event that starts the use case -->
- **Preconditions**: <!-- the state that holds before the trigger; the use case does not check it again -->

## 2. Main Success Scenario
<!-- Numbered steps, one actor action or system response each; cite the capability that owns a step's contract (usecase-writing) -->

1. <!-- Actor ... -->
2. <!-- The system ... (`CAP-<AREA>-<slug>`) -->

<!-- Add a Mermaid sequenceDiagram only to clarify handoffs. The numbered steps remain authoritative. -->

## 3. Extensions
<!-- Keyed to the step they branch from (`2a`, `2b`; `*a` for any step): the condition, the handling with its stable code, and where the use case resumes or ends -->

- **2a.** <!-- Condition -->: <!-- handling, e.g., the system refuses with `CODE` -->; <!-- resumes at step N | the use case ends -->.

## 4. Postconditions

- **Success guarantee**: <!-- the state after the main success scenario or a successful extension -->
- **Minimal guarantee**: <!-- what holds even when the use case ends in failure -->

## 5. Acceptance Criteria (Given / When / Then)
<!-- Use Example Mapping (usecase-writing). Group inputs only when the result and the actor's next action match. For repeated steps, a Covers | Given | When | Then table can replace the scenarios below. -->

### Scenario 1: [Main Success Scenario Name]
- **Covers**: main success scenario
- **Given**: <!-- Precondition -->
- **When**: <!-- Action occurs -->
- **Then**: <!-- Observable success guarantee -->

### Scenario 2: [Extension Scenario Name]
- **Covers**: <!-- all covered extension keys, e.g., 2a, 2b -->
- **Given**: <!-- Precondition -->
- **When**: <!-- Action occurs -->
- **Then**: <!-- Observable result, applicable code, resume or end point and guarantee -->
