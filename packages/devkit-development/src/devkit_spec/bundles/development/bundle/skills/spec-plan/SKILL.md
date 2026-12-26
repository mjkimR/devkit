---
name: spec-plan
description: Write plan.md for a spec, mapping requirements to architecture, capabilities, invariant documents, ADRs and invariants and weighing tradeoffs.
---

# spec-plan: Technical Planning Workflow

Design the solution for an agreed `spec.md` and write `plan.md` beside it, at the `specify` stage of
`sdd-spec-feature` or the `plan-tasks` stage of `sdd-spec-bugfix`. A bugfix bundle has no `plan.md` yet: create it
with frontmatter `id: PLAN-<slug>` and `spec: SPEC-<slug>`.

## Procedure

1. **Invariants**: start with `spec.md` §4 and its originals, before task links exist.
   Apply “Before a Unit edit” in `.devkit/managed/development/context/settled-decisions.md`.
   Reuse verified discovery for unchanged effects. Follow “Find what bears on the work” only for uncovered
   choices a person could care about. Keep its supplementary search lexical on every retry
   (`uv run devkit docs search "<topic>" --kind decision --mode lexical`). Check the design against accepted ADRs,
   `docs/system/architecture/` and affected capabilities and invariant documents (`devkit docs refs <ID> --direction in`). If an
   architectural invariant must change, propose an ADR (`docs/decisions/records/<YYYY-MM>/<YYYYMMDD>-<slug>.md`, template
   `.devkit/managed/docs/templates/decision.md`). Read planned rules and `status: planned` documents as the
   SDD context's Living Spec and Scope section directs.
2. **Choices**: inside the agreed intent, take the recommended option and record its reason. Outside it, raise a
   problem for the Host; a bugfix that needs a different defect scope returns to `characterize`.
3. **Design**: every user story and `[AC-NN]` scenario gets a handling component; no non-goal is planned. Name the
   components touched, their contracts (types, signatures, schemas; for a CLI or API its flags, codes and payloads),
   failure modes and any migration.
   If the change adds a function, class or component or merges copies of one, read
   `.devkit/managed/development/context/shared-code.md` and record its reuse decisions in section 2.
   Name the persisted formats, identity derivations, orderings and codes the change introduces, each with its owner
   by the fact-type table in `living-spec-writing`.
   Assess design, domain and operations against the actual change. For each responsibility record affected IDs
   or a prospective canonical destination, changed statements, source identity, one statement owner, maintenance
   action and verification; give a bounded source-based reason when unaffected. Back each unaffected-architecture
   claim by searching `docs/system/architecture/` for the changed mechanism's terms and checking every normative line
   found, not only the one you cite. Select only useful owner/detail links, with no fixed layer order or empty
   document requirement. Read the core role writing instruction before authoring; it owns identity, relations,
   artifacts and entrypoint eligibility.
4. **Verification**: name the tests and checks proving each scenario; a bugfix keeps its reproduction test as the
   regression test. For every decision scenario in `spec.md` §4, put its ID beside the original clause to read
   in `plan.md` §1 and beside its observable check in §6. Include an affected reproduction test.
   For a behavior-preserving change, name the tests that pin the current behavior and plan
   writing any missing ones in a task completed before the change. Type checks and lint do not pin behavior.

## Plan output

Rewrite the skeleton, keeping its frontmatter. Cite documents by full ID, the unit's own spec included. Sections 1, 2
and 6 always; the others only when the change has that content:

1. `Constitution & Invariant Review`: conflicts with ADRs, architecture, capabilities or invariant documents and the ADR each needs, or
   "None".
2. `Architecture Overview & Impact`: impacted components and what changes; new dependencies and why.
3. `Component & Interface Design`: a diagram and the normative interface snippet.
4. `Storage & State Management`.
5. `Error Handling & Edge Cases`.
6. `Verification & Test Plan`: the commands under the repository's test policy, and which results can be reused.

## Completion

- [ ] Every user story and scenario has an implementation path and no non-goal is planned.
- [ ] `devkit workflow next --unit <dir>` no longer reports `not-skeleton(plan.md)`.
