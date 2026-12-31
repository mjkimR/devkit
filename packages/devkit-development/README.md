# devkit-development

Install both Spec-Driven Development (SDD) and Adaptive commands in one optional distribution.
Select the `development` bundle to use either approach from the same agent session.
For just the document system, install `devkit-docs`.

## Install and Quick Start

For a fresh Git installation, use the same tag or commit across all devkit dependencies.
For a project with either standalone distribution, [rehearse the upgrade](../../guides/install/paired-development.md)
before changing dependencies.
For existing documentation, [review the preview](../../guides/install/existing-repository.md#check-saved-seeds)
before applying sync. The default `docs:core` selection creates missing project-owned starters.

```bash
uv add --no-build-package pyyaml --dev "devkit-development @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=packages/devkit-development"
uv run devkit sync --dry-run
uv run devkit sync
uv run devkit add development
uv run devkit status --bundles
uv run devkit spec policy
uv run devkit adaptive extensions show
uv run devkit sync --check
```

For release wheels, name every dependency from the [release inventory](../../guides/INSTALL_GUIDE.md#choose-the-runtime).
Use `devkit-development[search]` for dense and hybrid search.

Try `/adaptive-dev Cut test time in half without losing coverage` on an SDD project, or
`/spec Fix the checkout race` on an Adaptive project. The Host resolves a new request with
`uv run devkit config task-approach` and retains the task evidence on delegation and resume.
To run several independent tasks at once, add `with lead`, as in
`/adaptive-dev with lead: try a cache, fix the login bug and shorten the setup guide`. Each task gets its own lead,
which dispatches subagents for its parts. Without it, the Host chooses how to split and delegate the work.
The next ordinary request inherits the [project default](../../guides/INSTALL_GUIDE.md#adaptive-development).
[Adopting an SDD baseline](../../guides/install/adaptive-dev-sdd-adoption.md) is a separate choice.

## Commands and assets

Installation mounts both command groups through `devkit.commands` regardless of selection or approach.

- `devkit spec` provides `proposal`, `new`, `policy`, `scope`, `entrypoints`, `wave` and `worker`.
  It uses `[tool.spec]` for policy. Its version display retains the `devkit-spec` label.
  The wheel supplies document status, active-work and blockers providers, configuration, hygiene,
  integration readiness and post-finish extensions.
- The Adaptive Host runs `devkit adaptive extensions`, `plan`, `boundary` and `context`.
  Roles return evidence to the Host. Plans list checks without running them.
  Boundary records live under the common Git directory and leave tracked files, the index
  and worktree status unchanged.

The explicit `development:core` and `development:all` selections each deploy the entire bundle.
Each agent loads `uv run devkit get-context development` and only the selected approach's
`context/sdd.md` or `context/adaptive-dev.md` under `.devkit/managed/development/`.

- SDD supplies proposal and delivery workflows, stage skills, lifecycle rules, playbooks,
  subagents, `roles/` and `templates/`. Document rules belong to the `docs` bundle.
- Adaptive supplies `adaptive-dev`, its references, `steer`, the current-context template under
  `adaptive/templates/` and the `planner`, `implementer`, `reviewer`, `documenter`, `clarifier` and `lead`
  overlays under `adaptive/roles/`. The Host gives each overlay to an `essential` generic subagent.
  Domain bundles add roles, checks, gates and routes through `adaptive/extension.toml`.

## Recovering an assignment

When instructions change, notify affected delegates or hold their work. Check the assumptions and
source of late results before reuse. The binding Host can also update a live reader or writer with
`uv run devkit context correct`. Saving a correction does not deliver a message.

After context loss, reload `uv run devkit get-context development` first.
With optional notes, run `uv run devkit context refresh` in the bound checkout before reconstructing the task.
Reload the original approach and role guidance before acting.
Obtain the current brief and verify the latest instruction against the request and live work before acting.
The [recovery guide](src/devkit_spec/bundles/development/bundle/context/working-context.md) covers interrupted
actions, handoff and optional local notes from the distribution command `uv run devkit context`.
A new binding lets a distinct Codex thread read its reminders. For older bindings,
`refresh --confirm` can recover one assignment even if you lost its receipt.

Keep enough evidence to resume from the existing SDD handoff or Adaptive current context in another checkout.
Adaptive batch sequence notes stay in the Host's ignored scratchpad.

## Steering an active task

Informal suggestions leave the current plan intact. Use `/steer note <idea>` for a reminder or
`/steer consider <idea>` for a decision by wrap-up. Use `/steer require <constraint>` for a binding
condition and `/steer redirect <direction>` to change priorities.

Use `/steer converge` to finish and verify existing results, leaving new ideas as notes.
Restoring the session preserves convergence. Only `/steer resume` lifts it while the task is active.
Use `/steer stop` to interrupt product work and preserve recovery information.

## Structure and Verification

The platform and delivery layer owns this package (`ARCH-05-1-containers`). It depends on the
foundation libraries, distribution, harness and document system. The two import packages
remain separate. Each has its own `cli.py` and advisory definitions in `base/errors.py`.

- `src/devkit_spec/bundles/development/bundle/` contains all distributable assets.
- `src/devkit_spec/features/` contains proposals, scope, entrypoints, worker, delivery, policy and governance.
- `src/devkit_adaptive/features/` contains `extensions` (selected bundles, an unsynced source and
  `[tool.devkit-adaptive]`), `plan` (checks, roles and document targets per tier), `boundary` (per-task records,
  overlap and return audit) and `context` (checkpoint headings and the `Source:` line in `.devkit/adaptive-dev.md`).
  Public read modules are `features.extensions.usecases.resolve`, `features.boundary.usecases.changes` and
  `features.context.models.headings` under `devkit_adaptive`.
- Tests live in `tests/unit/`, `tests/integration/` and `tests/e2e/`. Helpers and a fixture domain live
  in `tests/support/`. Each rule keeps its tests in its own folder.

```bash
just test development
just smoke
```

## Documentation

- [SDD reference](../../docs/reference/development/reference/spec.md) and [Adaptive reference](../../docs/reference/development/reference/adaptive.md)
- SDD contracts include `CAP-HARN-command-mount`, `CAP-HARN-agent-guidance`, `CAP-DLV-proposal-planning`,
  `CAP-DLV-proposal-handoff`, `CAP-DLV-delivery-workflows`, `CAP-DLV-project-policy`,
  `CAP-DLV-sdd-baseline-adoption`, `CAP-COLL-work-scope-registry` and `CAP-DOCS-document-model`.
- Adaptive contracts include `CAP-DLV-adaptive-kernel`, `CAP-DLV-adaptive-development`,
  `UC-advance-an-idea` and `DESIGN-adaptive-extension-schema`.
- See `ARCH-05-2-components`, `ADR-paired-development-installation`, `ADR-document-system` and
  `ADR-adaptive-kernel-recast`. Bundle snapshots exclude this runtime package
  (`BUNDLE_SNAPSHOT_UNSUPPORTED`, `CAP-DIST-in-repo-bundles`).
- [Repository documentation](../../docs/README.md) and [contributor setup](../../docs/reference/development/setup.md)
