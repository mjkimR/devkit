---
reconcile_id: REC-planning-citation-guidance
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md
    resolution: modified
formal_docs:
  design: "none: the change edits Planning guidance wording and two capability statements; no DESIGN document describes the Planning reference or envelope recording, and no mechanism changes"
  domain: "none: no domain term is added or changed; finding, answer, reverify and PADR keep their existing meaning"
  operations: "none: no operational procedure, route or persisted state changes; the records a Planning run writes are unchanged"
---

# Reconciliation: `SPEC-planning-citation-guidance`

## Contract comparison

The targets follow the diff `c4f84c8f9..HEAD`.

- `CAP-DLV-workflow-envelopes` §1.1: the paragraph on user direction that answers no recorded question now names a
  user decision on a `challenger` `Decision needed:` finding no worker question carried as such direction, with no
  `answer` envelope and the resolving `reverify` naming the decision in its summary. It matches `planning.md` step 2's
  new item and the existing `worker-records.md` §2 line; `devkit workflow envelope answer` and the schema are
  unchanged. Verified by `test_planning_citation_guidance.py::test_a_finding_decision_no_question_carried_has_no_answer_envelope`.
- `CAP-DLV-delivery-roles` §4.1.2: beside the "hides missing IDs in prose" rule, the exception for a decision that
  exists only as a PADR on a `depends_on` proposal's own `plan-<slug>` branch: cite the proposal ID plus a short
  description until that proposal hands off; its handoff rewrites the proposal ID to the spec ID. It matches
  `planning.md`'s opening paragraph and the new step 3 item. The rewrite is the existing handoff rewrite of sibling
  drafts and `devkit rules fix` (`CAP-DLV-proposal-handoff`), unchanged. `RULE-document-reference` is unchanged.
  Verified by `test_planning_citation_guidance.py::test_a_dependency_still_in_planning_is_cited_by_proposal_id_and_description`.
- `CAP-DLV-proposal-planning` restates no citation or answer-recording rule, so it is not a target.
- No planned rule names this spec (`devkit docs refs SPEC-planning-citation-guidance --direction in` lists this bundle's
  documents and the provenance citations in the two targets' bodies, no `[planned: ...]` marker), so no marker is removed and no `contract` marker test is due.

Support, not Living Spec targets: the bundle source `planning.md`, its new guidance test and the sync output
`.devkit/installation.json`.

## Entrypoints

The two capabilities were touched only for wording; no entrypoint pair is written.

## Source feedback

- `FB-decision-needed-finding-answer-has-no-envelope`: fully addressed by AC-01 and AC-03, verified by the guidance
  test and `devkit rules check --ci --base c4f84c8f9`.
- `FB-sibling-padr-citation-in-parallel-planning`: fully addressed by AC-02 and AC-03, verified the same way.

Both files live in the `SPEC-planned-rule-markers` bundle, outside this worker's write scope; the Host sets them
`resolved` with a Disposition naming `SPEC-planning-citation-guidance`.
