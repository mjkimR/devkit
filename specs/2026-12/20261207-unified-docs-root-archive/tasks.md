---
id: TASKS-unified-docs-root-archive
spec: SPEC-unified-docs-root-archive
plan: PLAN-unified-docs-root-archive
---

# Task Breakdown: `SPEC-unified-docs-root-archive` Unify archives at each docs root

Leaves receive only the source and test paths of a task. The orchestrator keeps the Living Spec, guide and README paths listed in a boundary, the rebuilt viewer asset, `devkit sync`, the milestone renames and every Unit record. Wave 3 lands as one migration commit.

## Wave 1

- [x] [T-01] Add the archive layout helper (archivable directories, `logical_path`, `archive_root`, `archive_counterpart`) and make `living_path` map the logical path, with `logical=False` keeping the archive segment. Test both docs roots, non-archivable directories, `docs/_archive/packages/...` and the legacy roadmap archive, and test that an archived capability resolves at its physical path with its rule slugs.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/archive.py`,
    `packages/devkit-docs/src/devkit_docs/features/documents/services/namespaces.py`,
    `packages/devkit-docs/src/devkit_docs/features/documents/__init__.py`,
    `packages/devkit-docs/tests/unit/features/documents/test_archive.py`,
    `packages/devkit-docs/tests/integration/features/documents/test_archive_identity.py`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: .venv/bin/pytest packages/devkit-docs/tests/unit/features/documents/test_archive.py packages/devkit-docs/tests/integration/features/documents/test_archive_identity.py packages/devkit-docs/tests/integration/features/documents/test_namespaces.py_

## Wave 2

- [x] [T-02] Extend `RULE-id-convention` and `RULE-spec-format` to every docs root's archive, judged on the logical layout. Add the non-fixable placement-by-status and archive-directory findings. Keep entrypoint eligibility, `RULE-code-entrypoints` and `RULE-traceability-link` on the logical path. Test fixtures at `docs/` and a registered namespace.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance/usecases/id_convention.py`,
    `packages/devkit-docs/src/devkit_docs/features/governance/usecases/spec_format.py`,
    `packages/devkit-docs/src/devkit_docs/features/governance/usecases/code_entrypoints.py`,
    `packages/devkit-docs/src/devkit_docs/features/governance/usecases/traceability_link.py`,
    `packages/devkit-docs/src/devkit_docs/features/governance/services/role_artifacts.py`,
    `packages/devkit-docs/src/devkit_docs/features/governance/services/entrypoint_paths.py`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/tests/test_rule.py`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests/test_rule.py`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/code_entrypoints/tests/test_rule.py`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/traceability_link/tests/test_rule.py`,
    `packages/devkit-docs/tests/integration/features/documents/test_formal_kinds.py`,
    `packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/guide.md`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/guide.md`,
    `docs/capabilities/documents/CAP-DOCS-document-model.md`,
    `docs/capabilities/documents/CAP-DOCS-namespaces.md`,
    `docs/capabilities/governance/CAP-GOV-spec-rules.md`
  - _Requirements: AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: T-01_
  - _Exit-Check: .venv/bin/pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/tests packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/code_entrypoints/tests packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/traceability_link/tests packages/devkit-docs/tests/integration/features/documents/test_formal_kinds.py_

- [x] [T-03] Bind a missing reconcile target to its counterpart across the archive boundary in `devkit spec entrypoints derive`, counting each bound document once per bundle. Test a moved legacy target, a bundle listing both paths and a target with neither.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/entrypoints/services/derive.py`,
    `packages/devkit-spec/tests/integration/features/entrypoints/test_derive.py`,
    `packages/devkit-spec/tests/integration/features/entrypoints/test_formal_documents.py`,
    `docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md`
  - _Requirements: AC-07_
  - _Depends-On: T-01_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/integration/features/entrypoints/test_derive.py_

- [x] [T-04] Classify viewer documents by their logical path in `localDocsPath`, `isArtifactPath`, `formalArea` and `bookGroup`, keeping `supportRoot` and blob reads physical. Test an archived design and its support file at both roots, then rebuild the tracked viewer asset.
  - **_Boundary**: `packages/devkit-viewer/frontend/src/api/identity.ts`,
    `packages/devkit-viewer/frontend/src/api/documents.ts`,
    `packages/devkit-viewer/frontend/src/api/layout.test.ts`,
    `packages/devkit-viewer/frontend/src/features/document/formal.test.ts`,
    `packages/devkit-viewer/frontend/vite.config.ts`,
    `packages/devkit-viewer/src/devkit_viewer/static/`,
    `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`
  - _Requirements: AC-08_
  - _Depends-On: T-01_
  - _Exit-Check: bash scripts/viewer.sh test_
  - _Exit-Check: bash scripts/viewer.sh check_
  - _Exit-Check: bash scripts/viewer.sh lint_

- [x] [T-05] State the archive move in the retirement guidance of `living-spec-writing` and in the Living Spec archive sentences of the three package READMEs, then sync the bundle.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`,
    `packages/devkit-docs/README.md`,
    `packages/devkit-spec/README.md`,
    `packages/devkit-viewer/README.md`
  - _Requirements: AC-12_
  - _Depends-On: T-01_
  - _Exit-Check: .venv/bin/devkit sync --check_

## Wave 3

- [x] [T-06] Move milestone placement to the docs-root archive in Python: the placement predicate with legacy discovery, the `RULE-id-convention` milestone targets, remediations and history exception, the index history marker, the proposal roadmap reader and the Python viewer roadmap reader. Test history, dependencies, placement, legacy discovery and reopening at both roots.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/milestones.py`,
    `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py`,
    `packages/devkit-docs/src/devkit_docs/features/governance/usecases/id_convention.py`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/tests/test_rule.py`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests/test_rule.py`,
    `packages/devkit-docs/tests/integration/features/documents/test_milestones.py`,
    `packages/devkit-docs/tests/integration/features/documents/test_terminal_history.py`,
    `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/roadmap.py`,
    `packages/devkit-spec/tests/integration/features/proposals/test_roadmap.py`,
    `packages/devkit-viewer/src/devkit_viewer/features/browse/repositories/worktree.py`,
    `packages/devkit-viewer/tests/integration/features/browse/test_worktree.py`,
    `packages/devkit-viewer/tests/integration/features/browse/test_namespace_roadmap.py`
  - _Requirements: AC-09, AC-10_
  - _Depends-On: T-02_
  - _Exit-Check: .venv/bin/pytest packages/devkit-docs/tests/integration/features/documents/test_milestones.py packages/devkit-docs/tests/integration/features/documents/test_terminal_history.py packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/tests packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests packages/devkit-spec/tests/integration/features/proposals/test_roadmap.py packages/devkit-viewer/tests/integration/features/browse_

- [x] [T-07] Discover milestones at the docs-root archive, the namespace archive and the legacy roadmap archive in the TypeScript roadmap reader, and update the milestone frontend tests. Rebuild the tracked viewer asset.
  - **_Boundary**: `packages/devkit-viewer/frontend/src/api/milestones.ts`,
    `packages/devkit-viewer/frontend/src/api/milestones.test.ts`,
    `packages/devkit-viewer/frontend/src/api/roadmap.test.ts`,
    `packages/devkit-viewer/frontend/src/api/documents.test.ts`,
    `packages/devkit-viewer/frontend/src/features/dashboard/dashboard.test.ts`,
    `packages/devkit-viewer/frontend/src/features/dashboard/loading.test.ts`,
    `packages/devkit-viewer/frontend/src/features/roadmap/RoadmapView.test.ts`,
    `packages/devkit-viewer/src/devkit_viewer/static/`
  - _Requirements: AC-10_
  - _Depends-On: T-04_
  - _Exit-Check: bash scripts/viewer.sh test_
  - _Exit-Check: bash scripts/viewer.sh check_
  - _Exit-Check: bash scripts/viewer.sh lint_

- [x] [T-08] Move the ten done milestones to `docs/_archive/roadmap/` with `git mv` and update every document that states the milestone archive path: the milestone template, the two rule guides, the Backlog and next-work guidance, the three package READMEs, the roadmap README, the viewer reference, the milestone sections of the Living Spec and the guidance test. Sync the bundles and check the migrated checkout.
  - **_Boundary**: `docs/roadmap/_archive/`,
    `docs/_archive/roadmap/`,
    `docs/roadmap/README.md`,
    `docs/development/reference/viewer.md`,
    `docs/capabilities/documents/CAP-DOCS-document-model.md`,
    `docs/capabilities/documents/CAP-DOCS-namespaces.md`,
    `docs/capabilities/governance/CAP-GOV-spec-rules.md`,
    `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`,
    `docs/capabilities/harness/CAP-HARN-agent-guidance.md`,
    `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/milestone.md`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/guide.md`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/guide.md`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/milestone-completion.md`,
    `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_milestone_archive_guidance.py`,
    `packages/devkit-docs/README.md`,
    `packages/devkit-spec/README.md`,
    `packages/devkit-viewer/README.md`
  - _Requirements: AC-11, AC-12_
  - _Depends-On: T-02, T-04, T-05_
  - _Exit-Check: .venv/bin/pytest packages/devkit-spec/tests/integration/bundles/spec/test_milestone_archive_guidance.py_
  - _Exit-Check: .venv/bin/devkit sync --check_
  - _Exit-Check: .venv/bin/devkit rules check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD: 9fe112f7c85168687f823fa5abbbdbb532b0ca10
Observed base: 25b696c7e979
Task IDs: T-01

1. T-01 added `models/archive.py` (`ARCHIVE`, `archivable_directories`, `archive_root`, `logical_path`, `archive_counterpart`), exported it from `devkit_docs.features.documents`, made `living_path` map the logical path with a `logical=False` opt-out, and added `tests/unit/features/documents/test_archive.py` and `tests/integration/features/documents/test_archive_identity.py`.
2. The orchestrator implemented this wave serially. The legacy `<root>/roadmap/_archive/` has no counterpart, so derive never maps it.
3. The exit check passed (51 tests). The whole devkit-docs suite passed (1215 tests), so the logical `living_path` changes no existing rule result. Ruff and pyright on the documents feature passed.
4. None.
5. Wave 2 consumes `living_path` (logical by default), `archive_root`, `archive_counterpart` and `archivable_directories`.

### Wave 2 / attempt 1 — green

Starting HEAD: 6a384d449bf7cd083ef3a97ed7b3301707a462dd
Observed base: 25b696c7e979
Task IDs: T-02, T-03, T-04, T-05

1. T-02 (leaf) extended `id_convention.py` and `spec_format.py` to every docs root's archive, added the placement-by-status and archive-directory findings, updated docstrings of `role_artifacts.py`, `entrypoint_paths.py`, `code_entrypoints.py` and `traceability_link.py`, and added tests in the four rule test files and `test_formal_kinds.py`. T-03 (leaf) bound missing reconcile targets to their archive counterpart in `derive.py` with tests in `test_derive.py`; the orchestrator limited the counterpart to a target file that does not exist. T-04 (leaf) made `localDocsPath`, and through it `isArtifactPath`, `formalArea` and `bookGroup`, logical in `identity.ts` and `documents.ts`, with tests in `layout.test.ts` and `formal.test.ts`. The orchestrator declared the new tag in `vite.config.ts`, rebuilt the viewer asset under `packages/devkit-viewer/src/devkit_viewer/static/`, wrote the general archive rules in `CAP-DOCS-document-model`, `CAP-GOV-spec-rules`, `CAP-DOCS-namespaces`, `CAP-TRACE-code-entrypoints` and `CAP-VIEW-repository-viewer`, the two rule guides, `living-spec-writing.md` and the devkit-docs and devkit-viewer READMEs (T-05), and renamed the `#entrypoint-bearing-documents` and `#document-side` markers in `test_formal_documents.py` and `test_derive.py`. `devkit sync` wrote `.devkit/installation.json` (sync output).
2. The two CAP-TRACE-code-entrypoints rules took their blueprint names, `Entrypoint-bearing paths` and `Reconcile document side`, so every test marker of the old slugs moved with them. `vite.config.ts` and `test_formal_documents.py` joined the T-04 and T-03 boundaries; both lie in the payload's package scope. The devkit-spec README needed no Living Spec archive sentence. A shipped guide may cite no repository ID (`test_bundle_citations.py`), so the spec_format guide states the move in prose.
3. Each leaf's exit check passed; on the combined tree: devkit-docs, devkit-dev and entrypoints suites 1486 passed; `just test-affected --base 25b696c7e` 3551 passed with 1 failure (the bundle citation test), repaired and rerun green; viewer `test` 265 passed, `check` and `lint` clean; `just lint`, pyright on devkit-docs and devkit-spec, `devkit rules check` and `devkit sync --check` clean. Union inspection: every changed path lies in an assignment or the orchestrator's own paths; it cannot attribute an edit between concurrent siblings.
4. None.
5. Wave 3 consumes the archive-aware `RULE-id-convention` targets and the logical `localDocsPath`.

### Wave 2 / attempt 2 — green

Starting HEAD: 919e993cc808
Observed base: 25b696c7e979
Task IDs: T-02

1. The orchestrator repaired `packages/devkit-spec/tests/e2e/bundles/spec/test_formal_document_lifecycle_scenarios.py`: the composed formal-maintenance scenario now moves each retired node, and the retired maintained document with its support, into its docs root's archive and repairs the moved links before checking the rules.
2. The wave 2 affected selection did not run this e2e scenario; the wave 3 whole-package run exposed six placement errors there, which are the delivered `CAP-GOV-spec-rules#placement-by-status`. The path joined the T-02 boundary within the payload's devkit-spec test scope.
3. The scenario passed (9 tests) after the repair.
4. None.
5. The wave 3 migration commit follows.

### Wave 3 / attempt 1 — green

Starting HEAD: 4c799ec06
Observed base: 25b696c7e979
Task IDs: T-06, T-07, T-08

1. T-06 (leaf) changed `milestones.py` (docs-root archive predicate with `legacy`), `index.py` (history prefix only for completed spec bundle files), `id_convention.py` (milestone targets at `roadmap/`, the legacy `roadmap/_archive/` and `_archive/roadmap/`, placement findings, the history exception), `roadmap.py`, `worktree.py` and their tests. T-07 (leaf) changed `milestones.ts` and the milestone frontend tests. T-08 (orchestrator) moved the ten milestones with `git mv`, rewrote the milestone sections of `CAP-DOCS-document-model`, `CAP-GOV-spec-rules`, `CAP-DOCS-namespaces`, `CAP-VIEW-repository-viewer`, `CAP-HARN-agent-guidance` and `CAP-DLV-proposal-planning`, the template, both rule guides, the Backlog, completion and next-work guidance, the three READMEs, the roadmap README and the viewer reference, updated `test_milestone_archive_guidance.py`, rebuilt the viewer asset and ran `devkit sync`, which wrote `.devkit/installation.json` (sync output). All of it is migration commit 309d29c05.
2. The first attempt's renames were staged by `git mv` and entered the wave 2 repair commit 4c799ec06. Commit 0726b0849 moved them back on the wave 2 tree, and 309d29c05 carries the ten renames with every consumer. A historical milestone's off-layout path issue is reported under the same history exception as placement, so a done milestone outside every location is never silent. The milestone remediation text names concrete `docs/` and `docs/packages/<name>/` paths so `test_kind_table.py` keeps its prefix.
3. `git diff --find-renames=100% --name-status 309d29c05~1 309d29c05 -- docs/roadmap docs/_archive` lists ten `R100` rows. On the combined tree: devkit-docs, devkit-spec, devkit-viewer and devkit-dev suites 3650 passed; `just test-affected --base 25b696c7e` 3613 passed; viewer `lint`, `check` clean and `test` 273 passed; pyright on the three packages and `just lint` clean; `devkit rules check` exit 0 with no finding; `devkit generated check` and `devkit sync --check` clean.
4. None.
5. Review of the whole range follows.
