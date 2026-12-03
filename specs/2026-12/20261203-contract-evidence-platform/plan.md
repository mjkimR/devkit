---
id: PLAN-contract-evidence-platform
spec: SPEC-contract-evidence-platform
---
# Technical Plan: `SPEC-contract-evidence-platform` Contract evidence backfill for harness, distribution and foundation package tests

## 1. Constitution & Invariant Review

None. The change adds `pytest.mark.contract` markers that `CAP-DOCS-contract-evidence` defines and
`ADR-contract-marker-plugin` loads; no architecture invariant, capability rule or ADR changes. Living Spec documents
are not edited: marker evidence is computed by `devkit docs evidence`, never stored in `docs/`.

## 2. Architecture Overview & Impact

- Target area: the owned test directories below; no source module, dependency or document changes.
- Design, domain and operations impact: none. The change touches only test decorators; no persisted format,
  identity, ordering or code is introduced, and runtime behavior is unchanged.
- Bundle rule tests under `src/` are bundle sources. Each projected copy, if any, is refreshed with `devkit sync` and
  recorded as `(sync output)`.

### Planned Boundaries:
- `packages/devkit/tests/`
- `packages/devkit-dist/tests/`
- `packages/devkit-core/tests/`
- `packages/devkit-cli/tests/`
- `packages/devkit-mcp/tests/`
- `packages/devkit-advisory/tests/`
- `packages/devkit-catalog/tests/`
- `packages/devkit-starter/tests/`
- `tools/devkit-dev/tests/`
- `packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/agent_asset_wording/tests/`
- `packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/agent_guide_size/tests/`
- `packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/skill_document_size/tests/`
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/clean_artifacts/tests/`
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/tests/`
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/file_length/tests/`
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/tests/`
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/secret_leak/tests/`
- `packages/devkit-dist/src/devkit_dist/bundles/advisory/bundle/rules/unique_code/tests/`
- `packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/command_boundary/tests/`
- `packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/heavy_imports/tests/`
- `packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/layers/tests/`
- `packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/layout/tests/`
- `packages/devkit-catalog/src/devkit_catalog/cli_tool/bundle/rules/library_output/tests/`
- `tools/devkit-dev/src/devkit_dev/bundle/rules/architecture/tests/`
- `tools/devkit-dev/src/devkit_dev/bundle/rules/usecase-boundaries/tests/`

### Excluded Boundaries:
- `docs/` (source code, Living Spec, decisions)
- `specs/` other than this unit
- `.devkit/managed/` except tracked `devkit sync` outputs
- the test directories of `devkit-docs`, `devkit-viewer`, `devkit-spec` and `devkit-adaptive` (sibling units)

## 3. Component & Interface Design

Marker forms, per `CAP-DOCS-contract-evidence`: a function decorator ``@pytest.mark.contract("<CAP ID>#<slug>", ...)``;
a class decorator or module ``pytestmark`` only when every test in it verifies the rule; a ``pytest.param(...,
marks=pytest.mark.contract(...))`` only for the cases that verify it. One test may carry several rule IDs.

Work split (implementation choice: parallel readers own disjoint whole files, so no two write the same file; the
`code-reviewer` then samples every touched capability):

| Task | Owned files | Capabilities mainly in reach |
| :--- | :--- | :--- |
| 1.1 | `packages/devkit-catalog/tests/` | DLV bundle capabilities (deep research, design exploration, idea discovery, performance pass, review refactor, test management, UI/UX improvement, maintenance history) |
| 1.2 | catalog and `devkit-dev` in-source rule tests, `tools/devkit-dev/tests/` | `CAP-CLI-agent-cli-toolkit`, `CAP-DLV-release-handbook`, architecture rules |
| 1.3 | `packages/devkit-dist/tests/`, the `unique_code` rule tests | DIST, HARN guidance, ADV, GEN |
| 1.4 | `packages/devkit/tests/` rules, gate, generated, package and bundles tests; `devkit-agt` in-source rule tests | GOV, GATE, GEN, HARN |
| 1.5 | `packages/devkit/tests/` workflow, worktree, integration, compact, isolated execution, maintenance history and the remaining e2e tests | DLV workflow envelopes, WT, INT, CMP, COLL, maintenance history |
| 1.6 | `devkit-core`, `devkit-cli`, `devkit-mcp`, `devkit-advisory` and `devkit-starter` tests | CLI, ADV, INT, HARN command design and mount |

## 5. Error Handling & Edge Cases

- An unresolved or malformed marker fails collection (`DOCS_ID_UNRESOLVED`, `DOCS_RULE_UNRESOLVED`,
  `CONTRACT_MARKER_INVALID`); every partition verifies its files collect before handing back.
- A rule whose only verifying test is outside the write scope stays unverified and is named as a candidate.
- `just test-dist` does not validate `devkit-dist` markers; the workspace collection does.

## 6. Verification & Test Plan

- AC-01: `uv run devkit docs evidence -n 0 --format json` and `uv run pytest --collect-only -q` exit `0`.
- AC-02: `git diff ae8b585b0 -- <owned paths>` scanned for non-marker added or removed lines; `just test-affected
  --base ae8b585b0` (with its full fallback) and `just test-dist`; `devkit rules check --ci --base ae8b585b0`,
  `git diff --check`, `devkit sync --check`, ruff on touched tests.
- AC-03: `code-reviewer` sample of at least one pair per touched capability; loose tags removed and the sample
  widened.
- AC-04: `scratch/dev/measure.sh` reruns `devkit docs evidence --area <value>` and `devkit docs evidence <CAP ID>`
  for the before (ae8b585b0) and after counts; the uncovered list comes from `--uncovered`.
