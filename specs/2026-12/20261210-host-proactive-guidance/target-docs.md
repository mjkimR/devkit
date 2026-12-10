---
id: PROP-host-proactive-guidance-target
title: Target Living Spec Structure for PROP-host-proactive-guidance
status: draft
proposal: SPEC-host-proactive-guidance
created_at: 2026-12-10
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md
  - file: docs/capabilities/delivery/CAP-DLV-human-interaction.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
---

# [Blueprint] PROP-host-proactive-guidance: Target Living Spec Structure

Planning settled decisions D1 to D8, carried into `SPEC-host-proactive-guidance` section 5. No capability rule changes; every Living Spec edit
below is non-rule text. Line numbers are at HEAD `fdc71a9fb`. Item (f) is dropped (D8), so the request contract of
`CAP-DLV-human-interaction` (40-character title, one-renderer clause) gets no draft.

## 1. System Capabilities Plan (docs/capabilities/)

### Non-rule capability edits

- `CAP-DLV-delivery-roles` section 4.1.2 (lines 285-286, "The Host restates either worker's questions for the user"):
  becomes "The Host answers a worker question its held authority settles (`by: host`) and restates the rest for the
  user (what each answer decides, what each option leads to) rather than relaying the worker's wording" (D2).
- `CAP-DLV-workflow-envelopes` section 1.1 (line 76): "A run of delegated work leaves one `worker` envelope" becomes
  "A run leaves one `worker` envelope (a worker's, or the direct-mode Host's)", and "the questions it puts to a
  person" becomes "the questions it puts to the Host or the user" (D5, D6).
- `CAP-DLV-human-interaction` section 1 ("a question a delegated run recorded in its `worker` envelope") and section 2
  (the `choose` row and the paragraph after the table, "the person's choice and note"): add that the Host may answer a
  question within its authority, recorded `by: host` in the same `answer` envelope (D2, D5). The Answer-field
  definition of `context` ("what it rests on") stays and becomes the owner `worker-records.md` refers to (D7).
- `CAP-HARN-agent-guidance` skill table, `spec-review-proposal` row (line 227): the description adds "and run the
  acceptance, landing and handoff sequence" to match the widened skill description (D1).

## 2. Unaffected documents

- `CAP-DLV-delivery-workflows`: the `worker` row of section 4.5 already names the direct-mode Host (D5, D6); rule
  **`activity-effort` sets the review, never the floor** lists only the effort record of the `plan-accept` request, and
  D3 changes the decisions item that `workflows/sdd-proposal.md:111` owns.
- `CAP-DLV-proposal-acceptance` section 4.5: stays the normative owner D1 links; its text is unchanged.
- `CAP-DLV-proposal-planning`: rule 28 already names the direct-mode Host as a Planning runner (D4); rule 32 stays.
- `ADR-orchestration-workers` ("Run records and the hold"): D6 keeps one `worker` envelope per run; no supersession.
- `docs/architecture/`: searched for "question", "worker envelope", "accept-plan" and "handoff". `ARCH-04-1-ecosystem-boundaries`
  actor table (Human "answers questions", Host responsibilities, Planning Worker records questions) stays true under D2:
  the user still answers every question D2 escalates and the Host row excludes only inferring approvals and forging
  envelopes. `ARCH-04-2-delivery-policy` record table (worker envelope as the record of the turn, problems and effort)
  supports D6. `ARCH-04-delivery-strategy`, `ARCH-05-2-components` and `ARCH-06-runtime-view` describe modes per activity
  and the acceptance and handoff use cases, which D1 links and does not change. No normative line is affected.
