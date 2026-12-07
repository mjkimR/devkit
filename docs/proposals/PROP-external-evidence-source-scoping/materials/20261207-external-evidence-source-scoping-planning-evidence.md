---
id: MAT-external-evidence-source-scoping-planning-evidence
created_at: 2026-12-07
---

# [MAT-external-evidence-source-scoping-planning-evidence] Planning evidence at the Planning head

Facts read in the worktree of `plan-external-evidence-source-scoping` at `57a8f77e6` (base `6862c59bb` plus the
`status: reviewing` commit).

## Evidence sources today

- `.devkit/config.toml` declares one source, `viewer` (`command = ["bash", "scripts/viewer.sh", "contract-index"]`,
  `setup = "just viewer install"`), and `[worktree] setup = "just init && just viewer install"`
  (`ADR-evidence-source-failure` clause 3).
- `CollectEvidenceUseCase.execute` (`packages/devkit-docs/src/devkit_docs/features/evidence/usecases/collect.py`) runs
  pytest, then every parsed source; any source failure raises `EVIDENCE_SOURCE_FAILED`. `EvidenceReportUseCase`
  (`usecases/report.py`) resolves `ID` arguments and applies `--area` before calling the collection, so the selected
  capabilities are known before any source runs; `--uncovered` and `--status` filter after it.
- `parse_sources` (`services/sources.py`) allows exactly `name`, `command`, `cwd`, `setup`; the `[tool.docs]` reader
  (`features/documents/repositories/config.py`) checks only the `evidence` table's shape and owns the commented
  config template's source example.
- `scripts/viewer.sh` exits `2` for every action but `install` when `node_modules` is missing, `contract-index`
  included; a missing `node` surfaces as the shell's own failure. `packages/devkit/tests/integration/package/test_viewer_script.py`
  asserts exit `2` for `lint`, `check`, `test` and `build`.

## Viewer tags

- `packages/devkit-viewer/frontend/vite.config.ts` declares 32 rule-ID tags under `strictTags: true`; all 32 name
  rules of `CAP-VIEW-repository-viewer`. 14 test files under `frontend/src/` carry `tags:`.

## Current report

- `uv run devkit docs evidence --limit 1 --format json` with `node_modules` present: `rules` 730, `covered` 593,
  `uncovered` 137, `collected` 8157, statuses `implemented` 593, `review` 137, others 0; no notices. A strict report in
  the CI `viewer` job would therefore pass on this head.

## CI

- `.github/workflows/ci.yml` `viewer` job: Node 24, `just init viewer` (devkit-viewer, devkit-core, devkit-agt; no
  devkit-docs), `just viewer install|lint|check|test`, `devkit generated check viewer-assets`. The `workspace` job has
  the full environment and no Node. CI runs on `workflow_dispatch` and `workflow_call` (nightly, release), not per
  pull request.

## Consumers naming `EVIDENCE_SOURCE_FAILED` outside this proposal's boundary

- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md`,
  `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md`,
  `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`,
  `packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py`: owned by
  `SPEC-opt-in-contract-evidence`.
