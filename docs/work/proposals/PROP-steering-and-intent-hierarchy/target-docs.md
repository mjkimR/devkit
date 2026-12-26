---
id: PROP-steering-and-intent-hierarchy-target
title: Target Living Spec Structure for PROP-steering-and-intent-hierarchy
status: draft
proposal: PROP-steering-and-intent-hierarchy
created_at: 2026-12-26
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets: []
---

# [Blueprint] PROP-steering-and-intent-hierarchy: Target Living Spec Structure for Read project Steering before design choices and trace applicable Intent

This document defines the target blueprint of the Living Spec changes proposal PROP-steering-and-intent-hierarchy makes if it is accepted, its drafts for rules of capability and invariant documents included. It represents a hypothesis plan subject to adjustment during implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md targets.

---

## 1. System Capabilities Plan (docs/behavior/capabilities/ & docs/direction/invariants/)

<Write each rule of a capability or invariant document the proposal adds or changes as a rule draft here, a change
under a different bold name whose first sentence is Replaces **<current name>**., plus removed rules, new, renamed or
retired documents, scope, interface and code tables. List every changed Living Spec file in targets; capability and
invariant documents stay untouched until Development.>

---

## 2. Use Cases Plan (docs/behavior/usecases/)

<Specify new or modified UC documents, their scenarios and updated acceptance criteria.>

### Screens (docs/behavior/ux/)

<Only when the proposal changes what a person sees: one draft per screen, modal or panel in the ux template's shape
(ux-writing), with the use case step citations and root docs/reference/background/ux-objects.md or namespace
  docs/packages/<name>/reference/background/ux-objects.md rows they need; read both registers for namespace UX. Write IDs this proposal
creates as plain text. Drop this subsection otherwise.>

---

## 3. Architecture & Decision Impact (docs/system/architecture/ & docs/decisions/records/)

<Specify impacted ARCH documents and candidate ADRs (PADRs).>

---

## 4. Development Conventions & Governance (docs/reference/development/ & .devkit/)

<Specify new rules, workflows, skills, or CLI changes.>

---

## 5. System Before & After Comparison (Before & After)

<Compare As-Is and To-Be structures, optionally with Mermaid diagrams.>

---

## 6. Formal Responsibility Impact and Maintenance

<Assess domain, design and operations against this change. For each responsibility record affected canonical IDs
or prospective destinations, changed statements, source identity, one statement owner, action and verification.
For an unaffected responsibility give a bounded source-based reason; create no empty document or whole-layer prerequisite.>

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | <conceptual meaning or bounded unaffected reason> | <source and owner> | <action/check> |
| Design | <mechanism, independent detail/datasheet or bounded unaffected reason> | <source and owner> | <action/check> |
| Operations | <symptom/evidence/action-owner route or bounded unaffected reason> | <source and owner> | <action/check> |

<Use core per-kind instructions/templates and eligibility. Plan create/update/split/rename/root-move/reclassify/retire
for warranted subjects, sole statement ownership, independent detail IDs and one canonical parent per support artifact.
Composed rename/area/root moves carry support with its owner (the whole DESIGN bundle directory, or the DOMAIN/OPS
`<ID>/artifacts/` directory), preserve same-kind aliases and repair current references,
ordinary support links and relative source links; aliases never legalize old orphan folders. Split/transfer leaves
no duplicate/unowned support; cross-kind changes retire the old identity without cross-prefix aliases. Retire in the
source-deleting change, removing/replacing obsolete DESIGN entrypoints; keep historical coordinates with commit provenance.
Record modified/deleted canonical and support paths as prospective reconciliation targets and source-specific verification.>
