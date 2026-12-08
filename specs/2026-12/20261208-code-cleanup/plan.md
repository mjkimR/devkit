---
id: PLAN-code-cleanup
spec: SPEC-code-cleanup
---

# Technical Plan: `SPEC-code-cleanup` code-cleanup

## 1. Constitution & Invariant Review

- `ADR-remove-unused-cli-options-without-shims` covers decision 3: the `--effective` flag, the `--e2e` alias and
  `NestingDepth` are removed with their documentation and no shim.
- `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` covers DI1, DI9, X1 and X2: every agent-facing command is
  built by `devkit_command`, so the advisory fixes read `uv run devkit ...`.
- `ARCH-05-2-components` and `RULE-architecture`: no change may add a cross-feature edge. A helper two features of
  one package share goes to that package's `base` (or `utils`) module, which every feature may import; where no such
  placement exists the duplicate stays and the report names it.
- Decision 6 deletes `devkit_dist.features.project.models.invocation`, which `.devkit/architecture.toml` lists in
  `public_modules`; D5 and SP16 rename or drop the private targets its `usecase_exceptions` name
  (`devkit_docs.features.documents.usecases.browse._feedback_fields`, `_overlay_fields`, `_proposal_fields`,
  `_shown_status`; `devkit_spec.features.entrypoints.usecases.derive._check_options`). The architecture check refuses
  a missing public module and an unused exception, so these three items need exactly those entries edited; no new
  feature edge is needed. The Host authorized exactly those entry edits (removing the obsolete `public_modules` entry,
  adding one for the new module only if the check requires it, and the `usecase_exceptions` entries), with no new
  `feature_dependencies` edge.
- No accepted ADR or capability `MUST` changes; no new ADR is needed.

## 2. Architecture Overview & Impact

- Packages: `devkit-spec`, `devkit-docs`, `devkit-dist`, `devkit-agt` (`packages/devkit`), `devkit-adaptive` and the
  root `scripts/`; `devkit-viewer` is excluded.
- Removed public surfaces (decision 3): `devkit config show --effective` (`CAP-DIST-sync-and-transactions` and the
  distribution reference), `affected_tests --e2e` (the `just test-affected` recipe text and the exec reference) and
  `devkit_adaptive.base.errors.NestingDepth` (the adaptive reference).
- Removed library parameters (decision 2): `before_step` of the worktree `start` path (H1) and `before_registration`
  of the spec handoff use case (H2); no production caller passes them. `finish(before_step=...)` is unchanged.
- New dependency declarations: `devkit-docs`, `devkit-spec` and `devkit-adaptive` declare `devkit-dist` and
  `devkit-advisory` (decision 7). They are already installed transitively; `uv.lock` records the declared edges.
- Design, domain and operations documents: unaffected. The change removes or consolidates code with the same
  behavior; the only contract text it changes is the removed flag, alias and error class above.

## 3. Component & Interface Design

Placement choices inside the agreed scope (the recommended option each time):

- **Shared constants and predicates**: consolidated within the owning package. A helper several features use goes to
  the package `base` module (for example SP13's retained-base predicate, SP14's `is_sdd_owned` and SP15's
  `NOT_APPLICABLE` in `devkit_spec.base`); a helper one feature uses stays in that feature. Reason: no new feature
  edge.
- **Cross-package consumers** (D7's devkit-spec copies, X4, A2 = SP19): they import the definition the owning package
  provides in an earlier wave. A public module that a new import needs and the declaration lacks is a blocker, not a
  declaration edit.
- **Decision 6**: `packages/devkit-dist/src/devkit_dist/base/invocation.py` holds `AGENT_INVOCATION` and
  `devkit_command(arguments: str) -> str` with the current body. Every importer imports from there; a module that
  already names the value `DEVKIT` may keep that name as an import alias (`AGENT_INVOCATION as DEVKIT`), which keeps
  the diff mechanical and leaves one definition.
- **D5**: the four browse helpers lose their underscore and the CLI imports the public names. **SP16**: the use case
  validates its options and the CLI stops importing `_check_options`. **SP17**: the use case result carries the
  source SHA and the CLI reads it. **A2 = SP19**: the worktree lifecycle and integration service helpers other
  modules call become public, and every caller uses the public name.
- **DI1**: the advisory fixes build the command with `devkit_command("sync")`; a kept `SYNC_COMMAND` constant holds
  the `uv run` form, and the two same-named constants become one. **S2**: `selected()` returns a new set and its
  caller uses the return value.

## 4. Error Handling & Edge Cases

- `config show --effective` becomes Click's unknown-option usage error (exit 2).
- `affected_tests` forwards unknown options to pytest; after the removal `--e2e` reaches pytest and fails there, as
  any unknown option does.
- No advisory code changes except the removal of `ADAPTIVE_NESTING_DEPTH`, which nothing raises.

## 5. Verification & Test Plan

- Per wave, each task's `_Exit-Check:` runs on the combined tree, and the orchestrator runs `just lint-check` and
  `just check` once per wave.
- Before the final report: `just lint-check`, `just check`, `uv run devkit generated check`, `uv lock --check`,
  `just test-dist`, `uv run devkit rules check --ci --base 640cebe0e` and `just test-affected --base 640cebe0e`
  (keeping its `mode=full` fallback). AC-03 and AC-04 also run the commands they name.
- A test that only exercised deleted code is deleted with it; tests of moved names follow the move; no assertion is
  weakened.
- Reused result: main 640cebe0e passes `just test` (8282 passed).
