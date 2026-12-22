---
id: PLAN-document-content-graph
spec: SPEC-document-content-graph
---

# Technical plan for SPEC-document-content-graph

## 1. Constitution & Invariant Review

None. The accepted handoff at f8e054f8d retains the seven-column parser and document-only baseline.
Keep ADR-ux-interaction-occurrences and repair only its four draft traces at reconciliation.

## 2. Architecture Overview & Impact

Search of architecture for UX, interaction, matrix, graph projection and Cypher confirms ARCH-05-1-containers and
ARCH-05-2-components already place graph reads in documents. Governance continues consuming documents.
CAP-DOCS-document-model owns key and row meaning (US-1). CAP-DOCS-document-lookup owns grouping, handles,
codes, ordering and query properties (US-2, US-3). CAP-DOCS-docs-bundle teaches the optional syntax.
Reconcile PROP-document-content-graph-target and update the reference. Because detail consumes a token from a previous invocation, DESIGN-document-interactions owns
its derivation and evidence order. No new domain lifecycle or operational state. DESIGN-document-graph-refresh remains citation-only. The existing stale-read remedy applies.

## 3. Component & Interface Design

    captured index + texts -> shared UX reader -> selected interaction records -> matrices / isolated Cypher
                                          ↘ governance decisions

Use the following Python contracts to allow independent implementation. All new records are frozen dataclasses.
Paths below are relative to the documents feature except the existing governance reader.

- T-01 moves shared readers into services/ux.py. Keep use_case and ux_document signatures. Add
  UxDocument.items (entries with key, line, text), Interaction.cells (tuple of trimmed authored strings),
  Interaction.capability_span (absolute start,end character pair), StepRef.written (authored UC ID),
  Interaction.trigger (display), Interaction.selector (str or None), Interaction.selector_error
  ('absent', 'invalid' or None). Preserve the Step line/end line API and governance behavior.
- T-02 owns models/content.py and repositories/content.py. The latter exposes
  interactions(index: DocumentIndex, graph: Graph, files: dict[str,str]) -> tuple[Occurrence,...].
  In models/content.py define Binding(written: str, id: str|None, path: str|None, key: str|None,
  reason: str|None, line: int|None, text: str|None, fragment: str|None, rule_error: str|None).
  Binding defaults after written are None. Include resolved step/item source text and line for freshness.
  Occurrence(source: str, path: str, line: int, start: int, end: int, occurrence: str, cells: tuple[str,...],
  trigger: str, item: Binding, steps: tuple[Binding,...], global_reason: str|None, target: Binding,
  capabilities: tuple[Binding,...]). Item id is owner ID on success, key is selector. A global or empty Step has
  no steps. Malformed Step includes a failed binding. Empty Target reason 'absent', terminal reason 'terminal',
  written retains cell. Failed step/item bindings have reason even if a document resolved.
- T-03 owns models/graph.py and both cypher.py modules. Expose CONTENT_PROPERTIES mapping label or relation
  to scalar property names, extend LABELS and RELATIONS, expose Query.content bool after validation and
  repositories.cypher.execute(graph, query, rows=()) accepting Occurrence tuple. Include Interaction.source,
  occurrence, trigger, feedback, Step.key, ContentItem.key and capability edge written, fragment and rule_error.
- T-04 owns services/matrix.py. matrix(view, rows, seed, seed_path, direction, matrix, offset, limit)
  and detail(view, rows, handle, offset, limit) return dictionaries. Use 'm-' prefix with compact seed path
  identification and evidence digest so detail needs no seed argument. Common keys matrix, seed, direction,
  total, offset, limit, next (integer or null), truncated. Listing routes are flat dicts with handle, count,
  source, path, trigger, item, steps, from, to, target, capabilities, coordinate (step bucket for step-element).
  Use concise readable scalar strings for summaries. Detail occurrences use dataclasses.asdict on Occurrence.
  Oversize entries have omitted=true plus required handle/count or source locator.
- T-05 owns usecases/graph.py and cli/graph.py. Wire the above APIs, capture texts via DocumentIndex.load
  read callback for content reads only, project using those inputs, and render text with ARCH-08-1-agent-output.
  Keep ordinary path JSON. Add optional --matrix and --offset per SPEC-document-content-graph §5.
- T-06 exercises the real interface per MAT-document-content-graph. T-07 teaches authoring.

## 4. Storage & State Management

Use one in-memory projection per read so deletion or a changed step needs no invalidation protocol.

## 5. Error Handling & Edge Cases

Keep bad declarations inspectable. Use ARGUMENT_INVALID and exit 2 for matrix misuse and stale selection
or evidence. Keep graph byte and page bounds. Reissue paths with the same view before opening detail.

## 6. Verification & Test Plan

Use the exits in TASKS-document-content-graph on the combined tree and run committed rules checks against
6f63c4c0b. Compare the two incoming rows from MAT-document-content-graph and the depth-two incoming
CAP-DOCS-document-model#outcome-traces sample (limit 3, lookup path appeared three times on f8e054f8d).
Use one independent walkthrough of actual text, detail and query results with three informal scores.
