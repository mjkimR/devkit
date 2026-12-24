---
id: ADR-adaptive-doc-first-direction
title: Doc-first direction in adaptive development
summary: 'For adaptive development under the Doc-first Living Spec, we let the coordinator write status: planned documents and planned capability rules for agreed direction, folding the agreed shared-interface mark into them, to share one vocabulary with SDD, accepting a marker cleanup step at integration.'
proposal: SPEC-living-spec-guidance-cleanup
supersedes: [ADR-planned-direction-placement]
status: accepted
created_at: 2026-12-07
---

# [ADR-adaptive-doc-first-direction] Doc-first direction in adaptive development

Superseded in part by `ADR-adaptive-host-discretion`: clause 2 as a requirement; recording a shared interface that outlives its assignment stays available.

## 1. Context & Problem Statement

`ADR-planned-direction-placement` clause 9 leaves adaptive development without planned markers: its documenter writes
current state only, a marker needs a proposal or spec, and `CAP-DLV-adaptive-development` treats a document
describing unimplemented behavior as a defect unless it is a shared interface marked agreed. The milestone
`MS-living-spec-status-simplification` permits Doc-first design authoring in adaptive development, and its
dependencies remove the reason for clause 9: the planned-marker decision of `SPEC-decouple-planned-rule-markers` drops
the work ID from the marker, and the status decision of `SPEC-living-spec-status-unification` adds `status: planned`
documents while keeping `active` non-`CAP` bodies current-state-only. The adaptive "marked agreed" interface note is
then a second, adaptive-only way to write unbuilt direction, and in an `active` architecture document it contradicts
the current-state-only body rule.

## 2. Decision Drivers

- One vocabulary for unbuilt direction across SDD and adaptive development.
- `active` non-`CAP` bodies stay current state (milestone exit condition).
- No SDD record, Unit, approval or envelope enters adaptive development.
- Planned direction is removed or activated when the work integrates or is dropped, so it does not rot.

## 3. Considered Options

- **A. Keep clause 9**: adaptive development writes current state only and keeps its agreed-interface mark. Leaves two
  vocabularies and the mark inside `active` non-`CAP` bodies.
- **B. Add the planned lane, keep the agreed mark**: adaptive development may write planned rules and planned
  documents, and shared interfaces keep their own mark. Fewer document moves, but two marks for the same meaning.
- **C. Add the planned lane and fold the agreed mark into it** (selected): an outliving shared interface becomes a
  planned capability rule or a `status: planned` document. One vocabulary; an architecture-level interface needs a
  planned peer document.

## 4. Decision Outcome

Chosen: C, for one vocabulary and current-state `active` bodies.

Supersedes in part `ADR-planned-direction-placement`: clause 9, adaptive development without planned markers.

1. In adaptive development, the coordinator may record agreed direction before its code is retained as a
   `status: planned` document or a planned capability rule, with no SDD proposal or spec; the documenter reports
   neither as a defect. → `CAP-DLV-adaptive-development#planned-direction-documents` (MAY, MUST NOT).
2. A shared interface that outlives its assignment is recorded as a planned capability rule or in a `status: planned`
   document, and that ID plus source identity identify it; the separate "marked agreed" note is retired.
   → `CAP-DLV-adaptive-development#interface-identity` (MUST).
3. An unmarked statement of unimplemented behavior in an `active` document stays a defect.
   → `CAP-DLV-adaptive-development#planned-direction-documents` (MUST NOT).
4. When the Host integrates a retained result that delivers planned direction, it removes the marker or sets the
   document `active` in that integration; dropped direction is removed, or its document deleted or retired.
   → `CAP-DLV-adaptive-development#planned-direction-upkeep` (MUST).
5. Agents in either approach read planned direction as intended, not live, behavior and check runtime behavior against
   code, entrypoints or `devkit docs show`. → `CAP-HARN-agent-guidance#planned-direction-reading` and
   `CAP-HARN-agent-guidance#runtime-behavior-check` (MUST).

## 5. Consequences

- Positive: SDD and adaptive development write and read unbuilt direction the same way, and the planned counts and
  notices the dependencies add to the CLI cover adaptive projects too.
- Negative: an architecture-level shared interface needs a `status: planned` peer document instead of a note in the
  `active` one.
- Risk: planned direction left after an abandoned experiment;
  `CAP-DLV-adaptive-development#planned-direction-upkeep` and the milestone anti-rot review
  (`CAP-HARN-agent-guidance#milestone-code-sweep-offer` and `CAP-HARN-agent-guidance#non-blocking-anti-rot-findings`)
  surface it without a gate.
- Follow-up: `UC-advance-an-idea` step 5b5 and the adaptive `references/documents.md` and `roles/documenter.md`
  change with the rules in the same Development.

## 6. Confirmation

Restating IDs: `CAP-DLV-adaptive-development#interface-identity`,
`CAP-DLV-adaptive-development#planned-direction-documents`,
`CAP-DLV-adaptive-development#planned-direction-upkeep`, `CAP-HARN-agent-guidance#planned-direction-reading` and
`CAP-HARN-agent-guidance#runtime-behavior-check`; review only for the adaptive bundle wording.
`RULE-decision-supersession` checks the partial-supersession statement and, after handoff, the pointer in
`ADR-planned-direction-placement`.
