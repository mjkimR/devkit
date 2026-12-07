---
reconcile_id: REC-unified-docs-root-archive
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    resolution: modified
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/usecases/governance/UC-keep-the-living-spec-consistent.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/_archive/roadmap/MS-adaptive-development-runtime.md
    resolution: modified
  - file: docs/_archive/roadmap/MS-backlog-subagent-roles.md
    resolution: modified
  - file: docs/_archive/roadmap/MS-capability-contract-status.md
    resolution: modified
  - file: docs/_archive/roadmap/MS-documentation-system-evolution.md
    resolution: modified
  - file: docs/_archive/roadmap/MS-git-operator-lifecycle-refinement.md
    resolution: modified
  - file: docs/_archive/roadmap/MS-idea-incubation.md
    resolution: modified
  - file: docs/_archive/roadmap/MS-maintenance-operations.md
    resolution: modified
  - file: docs/_archive/roadmap/MS-maintenance-run-history.md
    resolution: modified
  - file: docs/_archive/roadmap/MS-monorepo-namespace-support.md
    resolution: modified
  - file: docs/_archive/roadmap/MS-ux-documentation.md
    resolution: modified
formal_docs:
  design: "none: rg -l _archive over docs/designs finds no design that describes archive placement, the logical path or milestone storage; no DESIGN states a retired-in-place layout"
  domain: "none: rg -l _archive over docs/domain finds nothing; the change adds no concept, identity or lifecycle beyond the CAP-DOCS-document-model rules"
  operations: "none: rg -l _archive over docs/operations finds nothing; no OPS routes a symptom through archive paths"
---

# Reconciliation of SPEC-unified-docs-root-archive

## Contract comparison

The comparison runs from the handoff `25b696c7e` to the Development head. The implementation landed in three waves. `309d29c05` is the single revertable migration commit: the ten R100 milestone renames plus every milestone-path consumer. The code review loop at `high` closed after two rounds (`review-01`, `reverify-01`, `review-02`, `reverify-02`).

| Living Spec owner | Delivered change and evidence |
| --- | --- |
| `CAP-DOCS-document-model` | The summary and rules 11-18 are delivered: `#archive-placement`, `#current-placement`, `#archive-directories`, `#logical-path`, `#archive-moves`, `#archive-link-repair`, `#archive-move-destination` and `#milestone-archive-placement`. The 3.2 `MS` row, the sentence under the kind table and the rewritten Milestone placement section are also in. Rule 14 defines the logical path for every archivable directory; milestone layout, placement and roadmap discovery use the physical path. This matches `living_path(..., logical=False)` in `id_convention.py` and `roadmap.py`. Evidence: `models/archive.py`, `services/namespaces.py`, `test_archive.py`, `test_archive_identity.py` and `test_milestones.py`. |
| `CAP-GOV-spec-rules` | 3.4 gains `#archive-scope` (the Living Spec kind directories of the archive; milestones under its `roadmap/` follow the Milestone validation contract on their physical path), `#placement-by-status` and `#milestone-placement-errors`; 3.5 gains its scope bullet and `#archive-in-scope`. The catalog row and the Milestone validation contract, including the history exception, are updated. Placement-by-status names the expected physical path for placement violations, and a non-fixable path issue naming the archive's directories for an archive-directories violation. Both match `_PLACEMENT_*` and `_ARCHIVE_DIRECTORY_ISSUE` in `id_convention.py`. Evidence: the id_convention and spec_format `test_rule.py`, and `test_formal_kinds.py`. |
| `CAP-DOCS-namespaces` | 3.4 names each docs root's `_archive/` and its kind directories, and the legacy `roadmap/_archive/` remains discoverable. 4.5 states that `living_path` applies the logical path first, and that `logical=False` keeps the archive segment for milestone placement (`services/namespaces.py`). |
| `CAP-TRACE-code-entrypoints` | **Entrypoint-bearing paths** and **Reconcile document side** replace the earlier rules under the new slugs. Contract markers moved to `#entrypoint-bearing-paths` and `#reconcile-document-side`. Derivation binds the counterpart only when the written file is absent, counts a bound document once per bundle, and reports `not-a-document` for a counterpart that exists but is no document. Evidence: `derive.py` (`_bound_document`, `_present_file`) and `test_derive.py`. |
| `CAP-VIEW-repository-viewer` | Rule 20 **Archived formal documents** classifies by `localDocsPath` and reads at the physical path. Section 5 Discovery covers the six milestone locations. Evidence: `identity.ts`, `documents.ts`, `milestones.ts`, `layout.test.ts` (all eight archivable directories at both roots), `formal.test.ts`, `milestones.test.ts` and `test_namespace_roadmap.py`. The built viewer asset was regenerated. |
| `CAP-HARN-agent-guidance` | The milestone storage paragraph names `<docs-root>/_archive/roadmap/`. Close, drop, reopen and legacy relocation each create the destination's parent, `git mv` and repair crossing links in one commit. The superseded readers-first batch wording is gone. Evidence: `test_milestone_archive_guidance.py`. |
| `CAP-DLV-proposal-planning` | The `milestone` field row names the docs-root archive path. The proposal reader (`roadmap.py`) accepts all six locations and compares the status the way the rules do. Evidence: `test_roadmap.py`. |
| `UC-keep-the-living-spec-consistent` | Extension 3b: a location that disagrees with status yields a non-fixable placement error naming the expected path. The fix moves nothing, and the agent moves the file with `git mv` and repairs links. |
| Glossary (`docs/steering/glossary.md`) | **Docs-root archive** and **Logical path** are added under Governance and Verification, both owned by `CAP-DOCS-document-model`. The archivable directories and the docs root are defined inside those rows. |
| Ten done milestones | Moved by 100% renames from `docs/roadmap/_archive/` to `docs/_archive/roadmap/`, with filename, ID, aliases, status, `depends_on` and assertions unchanged. `docs/roadmap/_archive/` no longer exists. |

Non-Living-Spec files that restate the contract changed with it:

- the `living-spec-writing.md` retirement steps, pinned by `test_archive_guidance.py`;
- the `id_convention` and `spec_format` rule guides;
- the milestone template, `backlog.md.jinja`, `milestone-completion.md` and `next-work.md`;
- the READMEs of devkit-docs, devkit-spec and devkit-viewer;
- `docs/roadmap/README.md`, `docs/development/reference/viewer.md` and the `docs/README.md` directory map.

## Planned direction

No targeted document carries a `[planned]` rule or `status: planned` frontmatter that this change delivers. The rule drafts in `target-docs.md` were written directly as current rules.

## Decisions

`ADR-docs-root-archive-placement` and `ADR-archive-moves-by-author` are in `docs/decisions/2026-12/`. The "Superseded in part" pointers in `ADR-roadmap-and-milestones-ledger`, `ADR-namespace-milestone-roots` and `ADR-viewer-namespace-roadmap-discovery` already repeat the placement ADR's statements at the handoff base, so this change edits none of them. They are listed in `target-docs.md` and verified here without a target row.

## Entrypoints

`devkit spec entrypoints derive` proposed the bundle's whole boundary for every target. Every changed source already lies under a directory its owner declares: `features/documents/` (CAP-DOCS-document-model), `features/governance/` (CAP-GOV-spec-rules), `features/entrypoints/` (CAP-TRACE-code-entrypoints), and `src/devkit_viewer/` plus `frontend/src/` (CAP-VIEW-repository-viewer). `features/proposals/usecases/roadmap.py` is a declared file entrypoint of CAP-DLV-proposal-planning, and `frontend/vite.config.ts` is build configuration (the contract-tag declaration), not a doorway file. So no pair is written. Rule 14 of CAP-DOCS-document-model carries a rule-level `Entrypoints:` line for `models/archive.py`. Tests, guides, READMEs and templates are no doorway files.

## Deferred work and source feedback

- No deferred work. An archive, restore or purge command and a reconcile `id` stay out of scope by settled decision.
- `FB-draft-rule-citation-flagged-in-target-docs` and `FB-historical-rule-citations-unchecked` stay open; this spec does not fix them.
- Disclosed history: commit `4c799ec06` accidentally carried the ten renames, and `0726b0849` reverted them. `309d29c05` remains the single revertable migration commit. The Host decides at integration whether to rewrite that history.
