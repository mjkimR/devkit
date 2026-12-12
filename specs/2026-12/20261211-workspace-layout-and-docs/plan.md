---
id: PLAN-workspace-layout-and-docs
spec: SPEC-workspace-layout-and-docs
---

# Technical Plan: `SPEC-workspace-layout-and-docs` Reorganize 0.2.0 Monorepo Package Layout, Package READMEs, and Documentation Hubs

Target Docs Blueprint: `PROP-workspace-layout-and-docs-target` (Living Spec targets for this plan and `reconcile.md`).

## 1. Constitution & Invariant Review

- `ADR-workspace-root-taxonomy` (accepted) decides the roots, the checked boundaries and the `packages/devkit-agt`
  rename; it supersedes in part `ADR-package-ownership-and-release-version` and `ADR-internal-repository-viewer`.
- `ADR-coordinated-0-2-0-baseline` (accepted) decides the coordinated 0.2.0 baseline and the persisted, permanent
  coordinated option; it supersedes in part `ADR-selective-package-versions` for 0.2.0 only.
- The partial-supersession notices of the three superseded ADRs were added at handoff; no other ADR body changes.
- `ARCH-07-deployment` 1.1 states the selective MUSTs; this plan adds the exception the coordinated ADR records.
- `ARCH-05-2-components` and AGENTS.md name `packages/<package>/src/` and `tools/<tool>/src/`; both are restated with
  the member roots. No capability rule changes (`CAP-GOV-spec-rules` default of `quick_references` stays, P4).
- Conflicts needing a new ADR: none.

## 2. Architecture Overview & Impact

| Area | Change |
| --- | --- |
| Tree | `git mv` of 13 units into `libs/`, `packages/`, `bundles/`, `extensions/`; `packages/devkit` → `packages/devkit-agt` |
| Root `pyproject.toml` | `members` = `libs/*`, `packages/*`, `bundles/*`, `extensions/*`, `tools/*`; ruff/pyright/pytest literal lists rewritten |
| Member `pyproject.toml` | sibling `../<pkg>` and `../../models/...` paths rewritten; versions and pins only by the coordinated prepare |
| `.devkit/` | `architecture.toml` roots, `generated.toml` viewer paths, `config.toml` `quick_references` |
| `scripts/` | discovery reads `[tool.uv.workspace] members` (one helper per language: `_lib.sh` for shell, a Python reader in `affected_tests.py` and `check_test_environment.py`); empty pattern fails |
| `scripts/releases/` | `--coordinated` on `prepare`; plan field `mode`; `compute()` reads it from the same-release pending plan |
| devkit-dev `RULE-architecture` | orphan-scan areas from members; root boundary check; guide text |
| devkit-dev tests | non-empty discovery asserts; literal-list coverage test |
| Runtime hints | `devkit-dist` `base/errors.py`, `devkit-viewer` `browse/models/errors.py` |
| Docs | Living Spec entrypoints and body paths, guides, hubs, READMEs, reference pages, release docs |

No new dependency or feature edge.

## 3. Component & Interface Design

### 3.1 Member discovery

- Shell: `scripts/_lib.sh` gains `member_patterns` (reads the `[tool.uv.workspace]` `members` array of the root
  `pyproject.toml` with awk, keeping discovery independent of the `python3` on PATH) and `member_dirs` (expands each pattern to directories holding `pyproject.toml`; a pattern that
  matches none prints `member root pattern matches nothing: <pattern>` to stderr and returns 1). Callers in
  `module.sh`, `dist_only.sh`, `viewer.sh` and `tests/e2e/smoke.sh` use it.
- Python: `scripts/affected_tests.py` and `scripts/check_test_environment.py` read the same list and raise
  `SystemExit` with the same message on an empty pattern.

### 3.2 Root boundary check (`RULE-architecture`)

```text
allowed(libs)       = {libs}
allowed(packages)   = {libs, packages, bundles, models}
allowed(bundles)    = {bundles}
allowed(extensions) = unchecked outward
allowed(tools)      = unchecked
extension members   : no member outside extensions/ may require one (tools/ included)
```

Each requirement of `[project] dependencies` + `optional-dependencies` is canonicalized; it maps to a member's first
path component, or to the first component of a `[tool.uv.sources]` `path` for a non-member. Unmapped names are
ignored. A violation is reported at the member's `pyproject.toml` line 1: `<member> requires <dep> under <root>/,
outside its allowed roots (<list>)`.

### 3.3 Coordinated mode

- CLI: `scripts/releases/cli.py` adds `--coordinated` (flag). Valid only with `prepare` without `--check` and without
  `--bootstrap`; otherwise `RELEASE_OPTIONS_INVALID`.
- `compute(root, baseline_path, *, builder=None, coordinated=False)`: `mode = "coordinated"` when the flag is set or
  the same-release pending plan (`pending()` result) has `mode == "coordinated"`. In that mode `changed` = every
  workspace distribution, reasons = `["coordinated"]` each, and every bundle version = release. The plan gets
  `"mode": "coordinated"` before sealing; a selective plan carries no `mode` key.
- `prepare(..., coordinated=False)` passes it through; `release()` recomputes through `compute()` and therefore reads
  the mode from the plan.

## 4. Storage & State Management

- Persisted format: `scripts/releases/pending.json` optional top-level `mode` (string, only value `coordinated`),
  owned by `ADR-coordinated-0-2-0-baseline` and `ARCH-07-deployment` 1.1. The inventory and the digest algorithm are
  unchanged.
- The committed 0.2.0 plan is produced only by `just version-sync --baseline <v0.1.7 release-inventory.json>
  --coordinated`; it is never hand-edited.

## 5. Error Handling & Edge Cases

- Empty member pattern: discovery fails nonzero with the pattern named (AC-03).
- `--coordinated` in an invalid combination: `RELEASE_OPTIONS_INVALID` (AC-08).
- `devkit-mcp` in the 0.1.7 baseline: no current project requires it, so preparation proceeds; the new plan's
  `packages`, `closure` and `requires` omit it (AC-10).
- The viewer static build: inputs move with the frontend; `devkit generated check` proves the tracked output is
  current or it is regenerated.

## 6. Verification & Test Plan

| AC | Proof |
| --- | --- |
| AC-01 | `git ls-tree` listing per root; `git log --follow` on one moved file per root |
| AC-02, AC-03 | `just test devkit-agt tests/integration/package` (module, viewer, test-environment scripts) and `tests/e2e/package/test_affected_tests.py`, with empty-pattern cases |
| AC-04 | new devkit-dev integration test over the literal lists |
| AC-05 | `RULE-architecture` rule tests with one violating fixture per root plus the repository pass |
| AC-06 | `uv run devkit rules check`; the two `rg` searches of AC-06 with its exclusions (they restate the `ADR-workspace-root-taxonomy` confirmation and add `docs/materials/**`, `handbook/**`); a JSON scan of `scripts/releases/pending.json` outside its `baseline` record |
| AC-07 | `devkit-dist` and `devkit-viewer` error-hint tests; `devkit rules explain RULE-document-reference` |
| AC-08, AC-09 | `test_selective_releases.py`, `test_release_cycles.py`, `test_version_script.py` coordinated cases |
| AC-10 | `just version-check --baseline <inventory>` on the final tree; a JSON scan of `pending.json` for `devkit-mcp` |
| AC-11, AC-12, AC-13 | review against the section lists; `devkit rules check` for link and ID checks |
| AC-14 | `just lint-check`, `just check`, `devkit rules check`, `devkit sync --check`, `devkit generated check`, `just test-affected`, `just test-dist`, `just smoke` |

## 7. Formal Responsibility Impact

| Responsibility | IDs / destination or unaffected reason | Statement owner | Verification |
| --- | --- | --- | --- |
| Architecture | `ARCH-05-1-containers` (taxonomy owner), `ARCH-05-2-components` (member roots, boundary check), `ARCH-07-deployment` (URLs, 1.1 exception) | those documents | review; `devkit rules check` |
| Design | `DESIGN-*` entrypoints of moved units, path only | each `design.md` frontmatter | `RULE-code-entrypoints` |
| Domain | Unaffected: no document under `docs/domain/` cites a moved unit path, a release version or the release mode; `DOMAIN-feedback-lifecycle`'s only source citations name `devkit-docs` and `devkit-spec`, which stay in `packages/` | `docs/domain/` | `rg` over `docs/domain/` for moved paths, versions and `selective` finds none |
| Operations | Unaffected: no document under `docs/operations/` cites a moved unit path, a release version or the release mode; `OPS-distribution-sync`, `OPS-spec-wave-recovery`, `OPS-host-hook-dispatch-routing` and `OPS-search-mode-and-model-routing` cite only `devkit-dist` and `devkit-spec` sources | `docs/operations/` | `rg` over `docs/operations/` for moved paths, versions and `selective` finds none |

## Planned Boundaries

- `packages/`
- `libs/`
- `bundles/`
- `extensions/`
- `tools/`
- `examples/`
- `docs/architecture/`
- `docs/capabilities/`
- `docs/designs/`
- `docs/usecases/`
- `docs/domain/`
- `docs/operations/`
- `docs/development/`
- `docs/decisions/`
- `docs/_archive/`
- `guides/`
- `scripts/`
- `tests/`
- `.devkit/architecture.toml`
- `.devkit/generated.toml`
- `.devkit/config.toml`
- `.github/`
- `pyproject.toml`
- `uv.lock`
- `justfile`
- `VERSION`
- `README.md`
- `AGENTS.md`

## Excluded Boundaries

- `models/devkit-embed/`
- `handbook/`
- `specs/` (except this unit)
