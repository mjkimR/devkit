---
id: PLAN-milestone-owned-membership
spec: SPEC-milestone-owned-membership
---

# Technical plan for `SPEC-milestone-owned-membership`

## 1. Constitution & Invariant Review

- AC-01, AC-02 and AC-03 implement the owner's decision in this task. A new ADR is required before implementation to supersede the membership clauses in `ADR-roadmap-and-milestones-ledger` §4 and revise the roadmap contract in `ARCH-01-introduction-and-goals`. Keep existing namespace roots and milestone prerequisites. For AC-03 the owner's follow-up allows the Adaptive scratchpad to mention milestone IDs without creating membership.
- AC-04 changes `CAP-DLV-proposal-authoring` and requires the same ADR to address historical placement in `ADR-shared-request-ownership` §4 and `INV-request-ownership#placement-on-return`. Preserve request identity, priority and history. Existing non-Markdown evidence stays readable.
- AC-05 retains `INV-request-ownership#absence-is-no-delivery`, `CAP-DLV-backlog-and-milestones` §3.2 and the presentation in `CAP-VIEW-repository-viewer` §5.

## 2. Architecture Overview & Impact

Keep the current package boundaries in `ARCH-04-1-ecosystem-boundaries`. Introduce no feature dependency.
For US-1, extend `documents/models/parse.py#parse_document` using `documents/models/parse.py#_field_references` for typed lists and source locations. Reuse `documents/repositories/graph.py#project_edges` for inverse discovery.
For US-2, extend `governance/usecases/document_reference.py#DocumentReferenceRule`. Check plain milestone tokens separately because `documents/models/parse.py#body_references` recognizes formatted citations only. Avoid changing how other prefixes resolve.

## 3. Component & Interface Design

```text
milestone.proposals -> proposal anchors -> roadmap and hygiene
milestone.depends_on -> other milestones -> readiness
```

`CAP-DOCS-document-model` owns the milestone interface. The optional YAML field `proposals` is a sequence of distinct exact proposal IDs. `CAP-GOV-spec-rules` owns errors for invalid targets, placement and external references. Remove proposal creation's `--milestone` and `-m` flags and corresponding API input. Keep the viewer's existing member ordering and status filters in `roadmap.ts#buildRoadmap`.

## 4. Storage & State Management

Move each existing proposal's placement to its owning milestone before removing that field. Remove legacy placement from historical Markdown specs and replace external citations with equivalent descriptions. Preserve the paths in `targets[].file` in `reconcile.md` and `target-docs.md` as filesystem change evidence. Leave scratchpad mentions in `.devkit/adaptive-dev.md` outside membership lookup. Omit milestone IDs from new `pickup.yaml` records. Explain the sequence in `guides/MIGRATION.md`. Update `DESIGN-proposal-handoff` with removal of consumed membership during transfer. Keep provenance separate from live membership under `INV-request-ownership`. Revise authoring guidance and templates so future work follows the same direction. Use existing lifecycle operations and review steps with no new background process or operator service.

## 5. Error Handling & Edge Cases

Reject invalid membership at document validation. Do not infer replacement proposals, convert placement to a prerequisite or silently copy obsolete fields. Check global and package roots together, including archived milestones. Keep milestone aliases and dependencies within the roadmap.

## 6. Verification & Test Plan

- AC-01 and AC-02 check graph direction, empty and invalid lists, exact anchor resolution and competing owners in document and rule tests.
- AC-03 checks plain and formatted IDs, metadata, legal milestone references and syntax placeholders in rule tests. Verify that scratchpad IDs create no members and that both change records accept milestone file paths in `targets[].file` while rejecting prose references.
- AC-04 checks creation options, SDD handoff, Adaptive pickup and retained history in lifecycle tests.
- AC-05 checks membership, readiness and closed milestone warnings in viewer and hygiene tests. Run `just viewer check`, `just viewer test` and the reported frontend check.
- Run `uv run devkit rules check`, `just lint-check`, `just check` and `just test-affected` on the combined change.
