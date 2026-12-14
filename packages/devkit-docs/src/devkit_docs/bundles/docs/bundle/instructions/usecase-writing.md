---
name: usecase-writing
description: Read before writing or editing a use case (docs/usecases/). Defines the goal, the main success scenario, extensions keyed to its steps, postconditions and Example Mapping to Given/When/Then scenarios.
---

# Use Case Writing

Start from the `usecase` template for one independent goal of one primary actor. List the capabilities the
steps rely on in `capabilities:`.

## Goal

- Split use cases only when the actor would pursue the outcomes independently. Keep one task together even when
  it spans several APIs, packages or capabilities. For example, parsing and validating a file can both be steps
  in importing it.
- `primary_actor` is the narrowest actor that fits (operator, AI coding agent, reviewer), not "user" when a narrower
  role exists. `supporting_actors` lists the actors the system calls on: subagents, a human approver, a remote host.
- **Goal**: the outcome the actor seeks and the value it gives, not a UI step or an implementation.
- **Preconditions**: only state the use case relies on without checking it; a condition the system checks is an
  extension.

## Main Success Scenario

- Three to nine numbered steps from the trigger to the goal, in the order they happen, with no branches.
- Each step is one action of an actor or one response of the system, written as its intent: "The agent requests the
  next stage", not the command line or its flags.
- Cite the capability that owns a step's contract by ID. Command syntax, exit codes, output formats and field lists
  stay in the capability; restate none of them here.
- When the project has UX documents, a step may cite the UX ID of the screen it happens on, next to its capability
  citations; a system step cites the screen its response appears on. Only a step that truly happens off screen (a
  mail sent, a background job) cites none, and says why with `off screen: <reason>` on the step, for example
  `2. The system sends the confirmation mail (`CAP-ACC-mail`). Off screen: the mail leaves by SMTP and nothing of it
  appears on a screen.` The reason names no screen; a step whose response appears on one cites that screen instead.
  An uncited step without the phrase is a coverage gap `RULE-ux-coverage` keeps warning about. The screen holds the
  interface detail; the step stays an intent (`ux-writing`).
- A long-running activity (a match, a recording, a session) is one step that cites the element where its outcome is
  perceived, not one step per moment of it. A judgement the system makes whose result reaches no element (a score
  computed, a device paired in the background) is classified `off screen: <reason>`; one whose result the person
  sees cites the element that shows it.

## Optional sequence diagram

- Add a `sequenceDiagram` in a fenced `mermaid` block after the steps only if it clarifies a handoff on the
  success path.
- Use the scenario's actor names and step numbers so readers can trace each exchange.
- Keep the numbered steps authoritative and update the diagram when the handoffs change.

For examples, see [devkit use cases](https://github.com/mjkimR/devkit/blob/main/docs/usecases/README.md).

## Extensions

- For each step, list the conditions under which it goes differently: a refusal, a failure, an alternative path.
  Key each to its step (`3a`, `3b`; `*a` for a condition at any step).
- Write each as the condition, the handling and the end: "the system refuses with `CODE`; the use case ends" or
  "...; resumes at step 4". Name the stable code an agent acts on; the code's full contract stays in the capability.
- Leave out conditions that change nothing the actor observes.

## Postconditions

- **Success guarantee**: the state after the main success scenario and after every extension that reaches the goal.
- **Minimal guarantee**: what the system keeps true when the use case fails: nothing is half-written, a refusal leaves
  the repository unchanged, the actor receives a directive.

## Acceptance Criteria by Example Mapping

1. From the linked rules, choose one example for the main success scenario and each distinct extension outcome.
2. Group inputs only when the actor observes the same result and takes the same next action. For example, two
   invalid inputs that end the import with `INVALID` and leave data unchanged can share an example. Show a
   retry separately.
3. Write each example as a titled Given/When/Then scenario. If steps repeat, a table with `Covers`, `Given`,
   `When` and `Then` columns can replace the scenarios.
4. In `Covers`, name the main success scenario or every extension key the example covers.
5. In `Then`, state the observable result. For failures, include the applicable stable code, where the flow
   resumes or ends and what the system guarantees.
6. Keep open questions with the active work until resolved.

## Current behavior

Fold retained behavior into the use cases it changes: steps, extensions, postconditions and scenarios.
