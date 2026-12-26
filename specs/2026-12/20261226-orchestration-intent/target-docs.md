---
id: PROP-orchestration-intent-target
title: Target Living Spec Structure for PROP-orchestration-intent
status: draft
proposal: SPEC-orchestration-intent
created_at: 2026-12-26
targets:
  - file: docs/direction/intents/delivery/adaptive-delegation.md
  - file: docs/direction/intents/distribution/explicit-delegation.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
  - file: docs/README.md
---

# [Blueprint] PROP-orchestration-intent: Target Living Spec Structure

Development copies the two records as they stand here. No capability rule is added, changed or removed, and no ADR.

## 1. Intent records

### `docs/direction/intents/delivery/adaptive-delegation.md`

````markdown
---
title: Free choice of method in adaptive development
summary: Read before choosing how an adaptive Host works or making one way of working mandatory for it; states that the choice stays with the Host.
---

# Free choice of method in adaptive development

Subject: delegation
Scope: adaptive
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-adaptive-host-discretion` leaves orchestration to the Host and states when a fixed limit is justified.

## Situation

A user hands a goal to the Host in adaptive development. The choice returns for each piece of work, when the Host
decides how to do it. It also returns when a change to a rule, skill, template, command or shared text would make one
way of working mandatory for the Host. If the user invokes `/orchestrate`, `global/intent/explicit-delegation` applies
instead.

## Priority

Reaching the goal freely comes before a uniform procedure. The accepted cost is less uniform runs, no bound stated. A
fixed limit comes first only where breaking it surely wastes or loses work, and the decision that adds it names that
loss. A possible risk or a tidier process is not enough. The user asked for this direction (`SPEC-adaptive-shared-worktree`
section 1).

## Left open

Within those limits, the Host chooses the pattern, the subagents and their nesting, the worktrees, the boundary
records, the reviews and the order of work. A recommendation stays a recommendation.

This covers how the Host works, not what it may do. The user's goal, constraints and permissions, the verification the
project requires and truthful reports stay binding (`CAP-DLV-adaptive-development#role-boundaries`,
`CAP-DLV-adaptive-development#verified-landing`, `CAP-DLV-adaptive-development#truthful-verification`).

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Examples: every fix must go to a subagent; each fix needs a delegate's name, a boundary record or a review; several
smaller edits that together leave the Host no way to make a fix itself.

## Examples

- Ordinary: the Host makes a small fix and runs its test itself, or hands both to a subagent
  (`CAP-DLV-adaptive-development#host-discretion`).
- Boundary: two agents need the same file in one worktree, so they edit it one after the other
  (`CAP-DLV-adaptive-development#one-writer-per-file`).
````

### `docs/direction/intents/distribution/explicit-delegation.md`

````markdown
---
title: Active delegation under explicit orchestrate
summary: Read before keeping work with the coordinator of an explicit /orchestrate or widening what it may keep; states that hands-on work is handed off even when that takes longer.
---

# Active delegation under explicit orchestrate

Subject: delegation
Scope: explicit
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-active-orchestrate-delegation` makes active delegation the only behavior and states the cost the owner accepts.

## Situation

A user invokes `/orchestrate` on a host with subagents, and no assignment or workflow sets a tighter limit
(`CAP-DIST-essential-bundle#outside-limits`). The choice returns whenever the coordinator could finish a piece of
hands-on work sooner itself. It also returns when a change to the skill, the shared stance or a rule would widen what
the coordinator keeps.

## Priority

Handing off hands-on work comes before finishing a small task sooner or with fewer tokens. The owner accepts that a very
small task can take longer than inline work and that more subagents use more tokens, no bound stated.

## Left open

The coordinator judges which quick lookups it needs to split the task, whether a repair still makes progress, which
available subagent replaces a missing one and when deeper nesting has a clear benefit (`ADR-orchestrate-fewer-limits`).

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Examples: the coordinator keeps any fix below a size or time limit; the skill gets a mode or level; repairs or
lookups get a fixed number; several smaller edits that together let a whole small fix stay with the coordinator.

## Examples

- Ordinary: one subagent gets the cause, the fix and the test of a small defect as one unit
  (`CAP-DIST-essential-bundle#active-delegation`, `CAP-DIST-essential-bundle#unit-size`).
- Boundary: the coordinator does a single trivial action itself when the brief would take longer than the action.
  Several in a row are handed off together, and a small fix with its test is no such action
  (`CAP-DIST-essential-bundle#active-delegation`).
````

## 2. Adoption

In `CAP-DLV-adaptive-development`, "Choice scope", as a block of its own after the `delegation` declaration:

```text
Scope: adaptive
Applies: global/intent/adaptive-delegation
```

In `CAP-DIST-essential-bundle`, "Choice scope", as a block of its own after the `delegation` declaration:

```text
Scope: explicit
Applies: global/intent/explicit-delegation
```

## 3. Directory map

Add one row to the table in section 1 of `docs/README.md`, after the `behavior/` rows:

| Directory | Focus Area | Description |
| :--- | :--- | :--- |
| **`direction/intents/`** | Intent Records | Settled trade-offs that recur, one ID-free file each (`<area>/<key>.md`); read them with `devkit docs choices` |

## 4. Formal responsibility impact

| Responsibility | Unaffected reason |
| --- | --- |
| Architecture | A search of `docs/system/architecture/` for `adaptive`, `orchestrate` and "Host chooses" finds one normative line on these choices, `ARCH-04-2-delivery-policy` line 51, which cites `ADR-adaptive-host-discretion` and stays true |
| Domain | No term, identity or lifecycle changes; the glossary already defines the Intent record |
| Design | The lookup reads both records as it is (`docs/decisions/materials/2026-12/20261226-orchestration-intent/20261226-orchestration-intent-evidence.md`) |
| Operations | No operator step or symptom changes |
| Use cases | No step changes |
