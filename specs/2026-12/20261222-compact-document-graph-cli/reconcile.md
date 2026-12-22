---
reconcile_id: REC-compact-document-graph-cli
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
    resolution: waived
    rationale: "Section 4.2 lists the five graph subcommands. The set is unchanged, and the section names no option."
  - file: docs/usecases/documents/UC-find-the-right-documents.md
    resolution: waived
    rationale: "The use case names graph in its scope only. No step, extension or postcondition describes an option or output that changed."
  - file: docs/decisions/2026-12/20261222-recompute-document-graph-comparisons.md
    resolution: modified
  - file: docs/decisions/2026-12/20261222-document-graph-refresh.md
    resolution: modified
  - file: docs/decisions/2026-12/20261222-ux-interaction-occurrences.md
    resolution: modified
  - file: docs/designs/documents/DESIGN-document-graph-refresh/design.md
    resolution: modified
  - file: docs/designs/documents/DESIGN-document-interactions/design.md
    resolution: modified
  - file: docs/development/reference/docs.md
    resolution: modified
  - file: docs/development/reference/gate.md
    resolution: modified
  - file: guides/INSTALL_GUIDE.md
    resolution: modified
  - file: packages/devkit-docs/README.md
    resolution: modified
related_designs: [DESIGN-document-graph-refresh, DESIGN-document-interactions]
formal_docs:
  domain: "none: Identity, alias precedence and rule resolution stay in DocumentIndex. The graph keeps its Node and Edge fields."
  operations: "none: The only recovery text concerned the removed cache. Capture failures keep their codes and remedies in the command reference."
---

# Reconciliation of `SPEC-compact-document-graph-cli`

No target has a planned rule or planned document that the change delivers. No source feedback and no support files.

- `CAP-DOCS-document-lookup` §3.10 gains six rules on paging, page progress, hidden history, filtered seeds, rule seeds and
  the single evidence command. Six rules keep their names with new text: **Review summary**, **Changed evidence**,
  **Oversized hop**, **Read isolation**, **Change evidence** and **Matrix evidence change**. **Snapshot refusal**
  and **Committable index** only drop publication and keep their conditions, codes and exits. **Projection check**,
  **Projection disagreement** and `DOCS_GRAPH_MISMATCH` are gone with `--check`. Section 4 states the new keys, text fields
  and handle forms. `usecases/graph_detail.py` joins the entrypoints.
- `CAP-DOCS-document-model` §3.4 loses the four rules on the saved baseline. **Incoming citations** stays and
  `test_graph_snapshots.py` covers it.
- `CAP-DOCS-namespaces` limits the graph entry of `--namespace` to the commands that accept it.
- `ADR-recompute-document-graph-comparisons` replaces `ADR-document-graph-refresh`, which is now superseded and no longer
  traces to removed rules. `ADR-ux-interaction-occurrences` drops its mention of the citation baseline.
- `DESIGN-document-graph-refresh` keeps its ID, because capabilities cite it. It drops source selection and the baseline
  datasheet and gains the change handle. The source is `repositories/graph_inputs.py` and `services/graph_changes.py`.
  `DESIGN-document-interactions` drops the view from the route handle and shows a current example. The source is
  `services/matrix.py`.
- `ARCH-05-2-components` still assigns graph projection to documents. No package, feature edge or dependency changed.
  `ARCH-05-1-containers` describes only the optional engine.
- Deferred work: none. Findings of `MAT-graph-cli-code-sweep` outside this scope stay recorded there.
