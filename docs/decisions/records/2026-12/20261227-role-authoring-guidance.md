---
id: ADR-role-authoring-guidance
title: "Load role guidance when writing a role"
summary: "For skill authors, we keep detailed role guidance in a conditional reference to avoid loading it for unrelated edits, accepting another read when deciding where a role belongs."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-shared-role-authoring
  - ADR-role-authoring-reference
---

# [ADR-role-authoring-guidance] Load role guidance when writing a role

## 1. Context & Problem Statement

Registering a role used by one skill exposes metadata outside its procedure. Most asset edits do not need
detailed role placement or path resolution. Authors who do need them should find both together. See
`ADR-skill-local-research-roles` for the local pattern.

## 2. Decision Drivers

- Avoid unnecessary global role metadata.
- Preserve native settings and explicit permission limits.
- Keep one owner for shared writing criteria.

- Keep common writing guidance short.
- Preserve one authoritative role guide and its permission distinctions.
- Keep role placement and path authoring together and discoverable.

## 3. Considered Options

### Own role placement in shared asset authoring guidance (ADR-shared-role-authoring)

- Expand skill-authoring into skill/subagent configuration authoring: combines distinct procedures and broadens
  its trigger.
- Keep role placement in agent-asset-writing and link from the playbook (placement revised below): shares the
  criterion without widening the playbook.

### Load detailed role authoring through the skill-authoring reference (ADR-role-authoring-reference)

- Retain detailed rules in the common instruction: immediately available, but loaded for unrelated edits.
- Keep a skill-authoring reference with conditional pointers (selected): one lookup when needed, less common context.

## 4. Decision Outcome

### Role selection and permissions

- Skill-only roles default to local files. Independent selection or native settings unavailable per invocation
  justify registration. (ADR-shared-role-authoring) → `CAP-HARN-agent-guidance` §4.3
- Bound each assignment and report host limits. A prompt cannot enforce a permission.
  (ADR-shared-role-authoring) → `CAP-HARN-agent-guidance` §4.3

### Authoring reference

- `skill-authoring/references/roles.md` owns role placement, bounded delegation and path-resolution authoring;
  the common instruction and playbook route to it conditionally. (ADR-role-authoring-reference) →
  `CAP-HARN-agent-guidance` section 4.3
- Existing local-versus-registered criteria, invocation distinctions and permission limits remain unchanged; the
  playbook retains its skill/playbook authoring trigger. (ADR-role-authoring-reference) →
  `CAP-HARN-agent-guidance` section 4.3

## 5. Consequences

Authors can avoid global role metadata without losing procedural detail. Native role settings require explicit
assessment. Existing bundles are not migrated by this writing change.

Common asset edits no longer load detailed role instructions. Role authors perform a conditional reference read.
No runtime, host variable or existing role behavior changes.

## 6. Confirmation

Existing authoring bundle tests check distribution, self-containment and budgets. Hygiene checks cover wording.
Review only for the placement criteria, conditional routing and truthful host limitations.

The authoring bundle integration test retrieves the installed playbook and verifies its linked reference files.
Asset hygiene checks and review verify conditional routing and preservation of the moved guidance.
