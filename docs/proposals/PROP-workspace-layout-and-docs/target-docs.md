---
id: PROP-workspace-layout-and-docs-target
title: Target Living Spec Structure for PROP-workspace-layout-and-docs
status: draft
proposal: PROP-workspace-layout-and-docs
created_at: 2026-12-11
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/_archive/capabilities/delivery/CAP-DLV-maintenance-history.md
  - file: docs/_archive/capabilities/delivery/CAP-DLV-test-management.md
  - file: docs/_archive/usecases/viewer/UC-read-decision-supersession.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/architecture/ARCH-07-deployment.md
  - file: docs/capabilities/cli/CAP-CLI-agent-cli-toolkit.md
  - file: docs/capabilities/compact/CAP-CMP-bounded-execution.md
  - file: docs/capabilities/delivery/CAP-DLV-cli-and-output.md
  - file: docs/capabilities/delivery/CAP-DLV-codex-dispatch.md
  - file: docs/capabilities/delivery/CAP-DLV-deep-research.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-design-exploration.md
  - file: docs/capabilities/delivery/CAP-DLV-idea-discovery.md
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
  - file: docs/capabilities/delivery/CAP-DLV-pilot-debrief.md
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
  - file: docs/capabilities/delivery/CAP-DLV-uiux-improvement.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-definitions.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
  - file: docs/capabilities/distribution/CAP-DIST-in-repo-bundles.md
  - file: docs/capabilities/distribution/CAP-DIST-manifest-spec.md
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
  - file: docs/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-document-search.md
  - file: docs/capabilities/gate/CAP-GATE-commit-gates.md
  - file: docs/capabilities/generated/CAP-GEN-tracked-artifacts.md
  - file: docs/capabilities/governance/CAP-GOV-evaluation-lifecycle.md
  - file: docs/capabilities/governance/CAP-GOV-rule-authoring.md
  - file: docs/capabilities/governance/CAP-GOV-rules-engine.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/harness/CAP-HARN-command-design.md
  - file: docs/capabilities/harness/CAP-HARN-isolated-execution.md
  - file: docs/capabilities/integration/CAP-INT-mcp-services.md
  - file: docs/capabilities/README.md
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
  - file: docs/capabilities/worktree/CAP-WT-task-worktrees.md
  - file: docs/decisions/2026-11/20261102-package-ownership-and-release-version.md
  - file: docs/decisions/2026-11/20261105-selective-package-versions.md
  - file: docs/decisions/2026-11/20261116-internal-repository-viewer.md
  - file: docs/designs/delivery/DESIGN-workflow-stage-evaluation/design.md
  - file: docs/development/ci-cd.md
  - file: docs/development/reference/advisory.md
  - file: docs/development/reference/compact.md
  - file: docs/development/reference/docs.md
  - file: docs/development/reference/distribution.md
  - file: docs/development/reference/gate.md
  - file: docs/development/reference/README.md
  - file: docs/development/reference/rules.md
  - file: docs/development/reference/search.md
  - file: docs/development/reference/spec.md
  - file: docs/development/reference/viewer.md
  - file: docs/development/reference/workflow.md
  - file: docs/development/setup.md
  - file: docs/usecases/delivery/UC-debrief-an-agent-session.md
  - file: docs/usecases/delivery/UC-discover-and-refine-an-idea.md
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
  - file: docs/usecases/delivery/UC-explore-a-design-problem.md
  - file: docs/usecases/delivery/UC-improve-an-interface-and-user-flow.md
  - file: docs/usecases/delivery/UC-research-an-idea-and-shape-a-roadmap.md
  - file: docs/usecases/harness/UC-design-command-entrypoints.md
  - file: docs/usecases/harness/UC-execute-an-isolated-command.md
  - file: docs/usecases/viewer/UC-read-area-status.md
  - file: docs/usecases/viewer/UC-read-formal-document.md
---

# [Blueprint] PROP-workspace-layout-and-docs: Target Living Spec Structure for Reorganize 0.2.0 Monorepo Package Layout, Package READMEs, and Documentation Hubs

This document defines the target blueprint of the Living Spec changes proposal PROP-workspace-layout-and-docs makes if it is accepted. It is a hypothesis plan subject to adjustment during implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md targets.

The `targets` list is computed for the chosen layout (`q1`, role-based roots): it names every Living Spec file that cites a moved or renamed unit's path (`packages/devkit/`, `devkit-advisory`, `devkit-cli`, `devkit-core`, `devkit-essential`, `devkit-catalog`, `devkit-starter`, `devkit-dispatch`, `devkit-viewer`) or a `packages/*`/`tools/*` glob, archived documents included (`RULE-code-entrypoints` checks them too). A recount at the Planning head over `docs/` without `docs/decisions/`, `docs/materials/` and `docs/proposals/` found 65 such files, all listed. The list adds `ARCH-05-2-components` and `docs/capabilities/README.md` (layout and hub text), the three ADRs that take supersession notices, and the two new reference pages of Planning decision P8 (`docs/development/reference/docs.md`, `docs/development/reference/spec.md`). `docs/materials/` and other ADR bodies keep their historical paths as records (`q3`).

---

## 1. System Capabilities Plan (docs/capabilities/)

No capability rule is added or changed: no numbered rule names a moved path, and the `quick_references` default in `CAP-GOV-spec-rules` stays (Planning decision P4). Non-rule changes:

- Frontmatter `entrypoints:` paths of the moved units in every listed CAP file (`RULE-code-entrypoints`).
- `CAP-DIST-content-packages` section 2 prose (the tool-installation form) and section 4.1 prose (the `HARNESS_INSTALL_FIX` directive) name `#subdirectory=packages/devkit-agt`. The `devkit-dist` URL does not change.
- `CAP-VIEW-repository-viewer`: its entrypoints and the section 6 prose (`:301`, not a numbered rule) name `extensions/devkit-viewer/frontend/`, following the superseded `ADR-internal-repository-viewer` location clauses. No numbered rule in the document names the path.
- `CAP-DIST-in-repo-bundles` and `CAP-GEN-tracked-artifacts` examples that quote this repository's `members` or `inputs` globs follow the new member roots.
- `docs/capabilities/README.md` adds an area-to-owning-package column (section 3.4 of the proposal).

---

## 2. Use Cases Plan (docs/usecases/)

Path-only changes: the `entrypoints:` of the listed UC files. No scenario or acceptance criterion changes.

---

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

- `ARCH-05-1-containers`: owns the layer taxonomy table (roots, units, checked boundaries); layer-grouped sections and Mermaid subgraphs replace arrival-order numbering; `devkit-adaptive` moves to the platform layer; node labels use the new paths.
- `ARCH-05-2-components`: names `[tool.uv.workspace] members` as the declaration of member roots, states the root boundary check of the architecture rule, and keeps `tools/devkit-dev`.
- `ARCH-07-deployment`: install URLs at `:29-37` follow the new paths; section 1.1 states the one-release coordinated exception of `PADR-coordinated-0-2-0-baseline` for both its distribution clause and its bundle clause, that the sealed plan records the mode, and that the coordinated option is used only for a release a decision record declares a coordinated baseline; the missing `scripts/releases/baseline-v0.1.6.json` citation is corrected.
- PADRs: `PADR-workspace-root-taxonomy` (supersedes in part `ADR-package-ownership-and-release-version` and `ADR-internal-repository-viewer`) and `PADR-coordinated-0-2-0-baseline` (supersedes in part `ADR-selective-package-versions`). Development adds a partial-supersession notice to each of the three superseded ADRs and changes no other ADR body text (`q3`).
- Unaffected: `ARCH-05-3-command-plugins` names no moved path in a normative line (`rg` over `docs/architecture/` for the moved units' paths found only the three files above).

---

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

- `docs/development/` pages in `targets`: install URLs and paths (`reference/{advisory,rules,workflow,search,gate}.md` and others found); `reference/README.md` follows the layer grouping, links `ARCH-05-1-containers`, lists `devkit-adaptive` in its table and links the new `reference/docs.md` and `reference/spec.md` instead of the `devkit-docs` and `devkit-spec` READMEs (wave 3, P8); `ci-cd.md` documents the coordinated option of `just version-sync` beside the selective flow (wave 2).
- `.devkit/architecture.toml` per-package `root` values; `.devkit/generated.toml` viewer paths; `.devkit/config.toml` `[rules.settings.RULE-document-reference] quick_references` keeping `docs/development/**/*.md` and `guides/**/*.md` and adding `<root>/*/README.md` for each member root.
- devkit-dev architecture rule: orphan-scan areas derived from the workspace members; the root boundary check over `[project]` `dependencies` and `optional-dependencies`; a test that the literal pyright, pytest and ruff lists cover every member.
- AGENTS.md: the Architecture section names the member roots instead of `packages/<package>/src/` and `tools/<tool>/src/`.

---

## 5. System Before & After Comparison (Before & After)

| Unit | Before | After |
| --- | --- | --- |
| `devkit-advisory`, `devkit-cli`, `devkit-core` | `packages/` | `libs/` |
| `devkit-dist`, `devkit-docs`, `devkit-spec`, `devkit-adaptive` | `packages/` | `packages/` |
| `devkit-agt` | `packages/devkit` | `packages/devkit-agt` |
| `devkit-essential`, `devkit-catalog`, `devkit-starter` | `packages/` | `bundles/` |
| `devkit-dispatch`, `devkit-viewer` | `packages/` | `extensions/` |
| `devkit-dev` | `tools/` | `tools/` |
| `devkit-embed`, example bundles | `models/`, `examples/` | unchanged |
| Distribution versions | 0.1.6 / 0.1.7 mix | all `0.2.0` |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | Unaffected: no domain concept changes, and `DOMAIN-feedback-lifecycle`'s only path citations (`:27`, `:69`) name `devkit-docs` and `devkit-spec` sources, which stay in `packages/`. | `docs/domain/` | `rg` for moved paths after the move finds none |
| Design | `DESIGN-*` entrypoints of moved units (path-only); no mechanism changes | each DESIGN bundle's `design.md` frontmatter | `RULE-code-entrypoints` passes |
| Operations | Unaffected: `OPS-distribution-sync`, `OPS-spec-wave-recovery` and `OPS-host-hook-dispatch-routing` cite only `devkit-dist` and `devkit-spec` sources, which stay in `packages/` | `docs/operations/` | `rg` for moved paths after the move finds none |
