# devkit: Agent Guide

Personal developer tools monorepo: Python packages managed with `uv` workspaces and `just`.

## Guardrails

Checks here prevent accidental mistakes; deliberate bypass by the owner is outside the threat model. Add a check only
at the relevant boundary for a concrete failure with a meaningful consequence; protect secrets, destructive
operations and published compatibility contracts.

## Compatibility

- Before devkit 1.0.0, skip backward-compatibility shims, legacy aliases and deprecation periods by default.
  Preserve user data and explicit compatibility guarantees.
- When an upgrade requires user action, include the steps in [guides/MIGRATION.md](guides/MIGRATION.md) in the same change.

## Architecture

Read `ARCH-05-2-components` before adding a package, feature, layer or test tier; the `devkit-dev` rules enforce it.

- Units live at `<root>/<unit>/` under the member roots `[tool.uv.workspace] members` declares (`libs/`, `packages/`,
  `bundles/`, `extensions/`, `tools/`; roles in `ARCH-05-1-containers`): sources in `src/`, tests in
  `tests/{unit,integration,e2e}/` mirroring source ownership, helpers in `tests/support/`, a rule's tests in
  `<rule>/tests/`.
- Each wheel owns its regular package by distribution name. `devkit-development` owns both `devkit_spec` and
  `devkit_adaptive`. `devkit-advisory` keeps the PEP 420 `devkit.advisory` namespace. No installed path belongs to two wheels.
- Behavior lives under `features/<feature>/` with only the layers it needs (`cli`, `http`, `usecases`,
  `services`, `repositories`, `models`); no package-level `core`, no logic in `__init__.py`. Feature edges are declared in
  `.devkit/architecture.toml` `feature_dependencies`; a payload delegating a cross-feature choice names them in its
  write scope or rules a new edge out.
- Exposed operations implement `devkit_core.base.usecase.BaseUseCase`; adapters call use cases, and services and
  repositories never import use cases or adapters.
- Never import `devkit_core.core` from `devkit_core.base`, an application package from `devkit-core`, `devkit_agt`
  from `devkit-dist` (`just test-dist` passes without `devkit-agt`), or `devkit_spec` from `devkit_adaptive` or `devkit_adaptive` from `devkit_spec`.
- Keep `justfile` recipes thin; shared shell logic goes in `scripts/`.

## Documentation

- `docs/behavior/capabilities/<area>/` is canonical for behavior, `docs/system/architecture/` for structure; keep
  `docs/reference/development/reference/`, package READMEs, bundle guides and `guides/` in step with them.
- `INV-request-ownership` is the counterpart of the docs bundle's `shared-backlog` instruction: when you edit either, compare
  both.
- Write in English, except a non-`en` release handbook under `handbook/<lang>/`.
- Before editing a bundle's skill, playbook, instruction, guidance fragment or guide, run
  `uv run devkit get-context authoring` and apply `agent-asset-writing`.
- Never commit `.env` or log secrets or PII.

## Agent-First Design

The primary consumer is an AI coding agent. Before changing a command, library API or guide, follow
`ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit`.

## Packages

`ARCH-05-1-containers` names each package's layer, role and boundary; the [README](README.md#structure) lists them by layer and each package's README is its entry point.

## Verification

Before completing code changes, run lint, type checks and `just test-affected` (do not suppress its automatic
`mode=full` fallback); no local full-suite run is required. A viewer frontend change also runs the command its
`[FRONTEND_CHECK: ...]` line names; when it alters what the page shows or does, use the `viewer-verify` skill too.
Commands: [setup](docs/reference/development/setup.md#3-common-verification-commands); integration, post-landing checks, E2E
and CI: [CI/CD](docs/reference/development/ci-cd.md).

<!-- DEVKIT:START -->
## devkit

- Before using assets of `advisory`, `authoring`, `development`, `devkit`, `devkit-dev`, `docs`, `harness`, run `uv run devkit get-context <bundle>` once per agent context and again after context loss; other installed bundles need no load.
- `devkit sync` manages this block: edit only outside its markers, and never edit `.devkit/managed/` or projected agent files; change the source bundle or use `devkit override`.
- New task: `{"mode":"new","task_id":"<id>"}` to `uv run devkit config task-approach`. Add `entry` only for explicit `/spec` or `/adaptive-dev`. Verify original evidence on resume. Load `uv run devkit get-context development` and selected context. Stop if prerequisites are missing.
- Before document work, run `uv run devkit get-context docs`.
<!-- DEVKIT:END -->
