# Move to paired development

Use this procedure before replacing `devkit-spec`, `devkit-adaptive` or both with `devkit-development`.
For a first installation, follow [Select development](../INSTALL_GUIDE.md#select-development).
For withdrawal, go to [Remove or reinstall](#remove-or-reinstall).

Keep the [installation ground rules](../INSTALL_GUIDE.md#ground-rules) and the
[project's dependency group](../INSTALL_GUIDE.md#keep-the-projects-dependency-group).
Check [other applicable migrations](../MIGRATION.md) before changing dependencies.
Include their steps in the rollback plan. Rehearse every step on an isolated copy before changing the live project.
Package replacement and each sync commit separately. A single dry run covers only its own operation.

## 1. Inspect the old installation

Start with a working environment. If it is missing, first use the
[locked restore procedure](existing-repository.md#already-installed).
Use the existing environment without refreshing it. Keep reports private and redact credentials,
local paths and personal settings before sharing them.

```bash
git status --short
uv run --no-sync python - <<'PY'
from importlib.metadata import distributions
for dist in distributions():
    name = dist.metadata["Name"].lower().replace("_", "-")
    if name.startswith("devkit-"):
        print(name, dist.version)
        for entry in dist.entry_points:
            if entry.group in {"devkit.bundles", "devkit.commands"}:
                print(" ", entry.group, entry.name, entry.value)
PY
uv run --no-sync devkit status
uv run --no-sync devkit status --bundles
uv run --no-sync devkit config show
uv run --no-sync devkit override list
uv run --no-sync devkit sync --check
```

Compare these results with the lock, package sources, shared and local config and
`.devkit/installation.json`. Inspect `[presets]` including explicit `false`, bundle variables,
`[subagents.roles]`, agent targets and the effective development default. For each override,
save its local delta with `uv run --no-sync devkit override diff <bundle>:<asset>`.
Inspect the actual overrides and their originals under `.devkit/overrides/.baseline/` too.

| Evidence | Plan |
| --- | --- |
| Neither installed, no legacy assets or references | Leave development absent. Check existing commands and selection. Stop here. |
| Only SDD or only Adaptive | Replace its requirement with the paired distribution. Show both entries in the adoption preview. |
| Both installed | Replace both requirements together. Keep each required extra and one source per distribution. |
| Installed but unselected | Keep assets unselected unless the project chooses adoption. |
| An explicit opt-out, including one workflow enabled and the other refused | Stop. Offer to retain the old installation, disable both or explicitly adopt both. Never infer consent from the default. |
| Missing provider, duplicate entry points, mixed release sets or old and paired wheels together | Stop. Restore a coherent environment from a known lock in a clean location. Never overlay wheels that own the same Python paths. |

Compare versions with their release inventory or pinned commit. Unchanged wheels can have an earlier version.
Stop on unsupported presets, a pending transaction, an unsafe path, edited managed files, conflicting
destinations, missing baselines or unresolved drift. Follow the diagnostic with the matching runtime.
Preserve edits for review. Rehearse again from a clean, verified starting point after any repair.

## 2. Prepare a restorable rehearsal

1. Pause project writers. Keep the old runtime available. Take a private filesystem snapshot with
   file modes and a manifest of paths and digests, including ignored and untracked files.
   Record absent destinations too. Include dependency declarations, source pins, lock, all of
   `.devkit/` (including local settings, render state, receipt, overrides and baselines), root
   guidance, native projections, hook files, project workflows and role directories.
   Preserve `specs/`, `docs/`, `.devkit/adaptive-dev.md`, task evidence and Git work records.
2. Restore the snapshot to an isolated Git repository at the same revision. Ensure its Git directory,
   hooks, environments and writable paths are independent of the live repository. A linked worktree
   shares Git state. A fresh clone alone lacks ignored files. Verify the manifest and inspect the
   restored configuration before running commands there.
3. In the copy, recreate the old environment from its original lock with `uv sync --locked`.
   Repeat the inspection. Require equivalent status and selections. Rehearse the remaining steps here,
   including restoring the snapshot after a simulated verification failure.

For example, with `snapshot` and `candidate` set to absolute directory paths, these read-only
comparisons report changed files, modes and paths present on only one side. Inspect the Git
metadata and environment separately. Add any custom environment directory to the exclusions.

```bash
rsync -ainc --exclude=/.git --exclude=/.venv "$snapshot/" "$candidate/"
rsync -ainc --exclude=/.git --exclude=/.venv "$candidate/" "$snapshot/"
```

### Compare workflow bindings

Where workflows are installed, run `uv run --no-sync devkit workflow validate` before and after
the change. Record each stage's effective contract, including stages outside the current Unit.

```bash
uv run --no-sync python - <<'PY'
from hashlib import sha256
from pathlib import Path
from devkit_agt.features.workflow import Workspace

workspace = Workspace(Path.cwd())
roles = workspace.roles() or {}
for workflow in workspace.definitions():
    for stage in workflow.stages:
        role = roles.get(stage.role)
        if role:
            contract = Path(role.path)
            print(workflow.id, stage.id, stage.role, stage.skills, role.subagent,
                  contract, sha256(contract.read_bytes()).hexdigest())
        else:
            print(workflow.id, stage.id, stage.role, stage.skills, "builtin or missing")
PY
```

Inspect the actual contract, its `skill`, its generic subagent and limits, and the referenced skill files.
Check project-local shadows in the configured `[workflow]` directories `roles_dir` and `definitions_dir`.
For each active Unit compare `uv run --no-sync devkit workflow next --unit <dir> --format json`,
including the stage, delegation and next skill. Validation alone can pass with the wrong implementer.

If both legacy bundles supplied `implementer`, old validation can already report
`ROLE_FILE_CONFLICT`. Record the competing contracts and require a verified mapping for every
affected stage. Retain the old environment if you cannot establish the intended contract.

Workflow lookup sees direct children of a bundle's `roles/`. In a formerly Adaptive-only project,
`implementer` can now resolve to the SDD role and `planner` can disappear. Stop on any missing,
changed or shadowed binding. For a project workflow using both Adaptive roles, rehearse this mapping.

1. In the project's `roles_dir` (default `.devkit/roles/`), create `project-implementer.md` and
   `project-planner.md` from the reviewed effective Adaptive contracts, retaining local changes.
   Set each `role` to its filename stem. Keep `subagent: implementer` and `subagent: role-worker`
   respectively, `skill: adaptive-dev` and the original limits. Update asset paths to the paired locations.
2. Change only that project's corresponding stages to `role: project-implementer` and
   `role: project-planner`. Avoid shadowing SDD roles. Include these edits in the preview and rollback.
3. Rerun validation and the comparison. Account for each path or digest change explicitly.
   If an active task cannot keep its contract, retain the old setup.

## 3. Rehearse the cutover

1. With the old environment, withdraw just the deployed legacy bundles. For both, run the following.
   If only one is deployed, pass only its name to both commands.

   ```bash
   uv run --no-sync devkit remove spec adaptive-dev --dry-run
   uv run --no-sync devkit remove spec adaptive-dev
   ```

   Keep the old overrides and baselines. Inspect `OVERRIDE_RETAINED` and `OVERRIDE_ORPHANED`.
   Resolve any surviving projection as described under [removal](#remove-or-reinstall) before reusing its path.

2. Edit the direct requirements and source pins in one change. Replace the old packages in the
   original dependency group with `devkit-development` or `devkit-development[search]`.
   For Git, change the source key and subdirectory to `packages/devkit-development` and align all
   devkit sources on the chosen ref. For wheels, use the complete [inventory](../INSTALL_GUIDE.md#choose-the-runtime).
   Retain independently needed dependencies, including `devkit-docs[graph]` for Cypher.
   Keep the old environment intact. For the rehearsal, set `UV_PROJECT_ENVIRONMENT` to a fresh
   absolute directory outside both trees. For live replay, preserve the old environment separately
   and recreate the project's environment at its usual path so hooks and commands keep working.

   ```bash
   uv lock --no-build-package pyyaml
   uv sync --locked --no-build-package pyyaml
   uv run --no-sync python -c "import yaml; assert hasattr(yaml, 'CSafeLoader')"
   ```

3. In shared config retire the resolved `spec` and `adaptive-dev` preset keys, including any
   `spec = false` produced by removal. For agreed withdrawal, keep `development` disabled.
   Preserve `[development]`, `[tool.spec]`, `[tool.devkit-adaptive]` and unrelated settings.
   Re-key model settings such as `[subagents.roles."spec:development-worker"]` to
   `[subagents.roles."development:development-worker"]`. Check each target is a real subagent.
   Replace qualified playbook references such as `spec/sdd-baseline` with `development/sdd-baseline`.
   Review bundle variable mappings and local guidance. Keep command, task and skill names unchanged.
4. For explicit adoption, select both entries. For an unselected installation, use
   `uv run devkit sync --dry-run` and `uv run devkit sync` instead and skip step 5.

   ```bash
   uv run devkit add development --dry-run
   uv run devkit add development
   ```

5. For each affected override, create its paired asset once from the paired upstream.
   Use the old baseline and override to apply just the reviewed local delta to that fresh copy.
   Retain the new baseline unchanged. Do not force an overwrite or accept drift to clear a warning.

   | Old asset | Paired asset | Path under `.devkit/overrides/development/` |
   | --- | --- | --- |
   | `spec:roles` | `development:roles` | `roles/` |
   | `adaptive-dev:roles` | `development:adaptive-roles` | `adaptive/roles/` |
   | `spec:templates` | `development:templates` | `templates/` |
   | `adaptive-dev:current-context-template` | `development:current-context-template` | `adaptive/templates/current-context.md` |
   | `spec:spec-pointer` and `adaptive-dev:adaptive-dev-pointer` | `development:development-pointer` | `guidance/development-pointer.md` |

   For example, merge the changes from `.devkit/overrides/.baseline/adaptive-dev/roles/implementer.md`
   to `.devkit/overrides/adaptive-dev/roles/implementer.md` into the paired Adaptive overlay.

   ```bash
   uv run devkit override create development:adaptive-roles
   # Apply the reviewed delta to .devkit/overrides/development/adaptive/roles/implementer.md
   uv run devkit override diff development:adaptive-roles
   uv run devkit sync
   ```

   For unchanged asset IDs, confirm the paired path from `status --bundles`. Stop on ambiguous destinations,
   missing originals, incompatible edits or an existing target. Resolve the two pointer deltas together
   into one routing line of at most 300 bytes. Never choose one silently.

## 4. Verify and replay

Repeat the metadata and status checks from step 1 against the paired runtime.
Require one owner for each command and a single `development` bundle. The version line for
`uv run devkit spec --version` retains the `devkit-spec` label.
Check `uv run devkit adaptive extensions show`, retained overrides and unrelated commands.
For adoption, verify both entries on each configured host, both context files and the shared
`uv run devkit get-context development` result. Repeat the workflow comparison.
Confirm a second `uv run devkit sync` changes no files and `uv run devkit sync --check` exits zero.

Compare snapshot and rehearsal manifests. Present the requirement and lock diff, preset changes,
managed and projected paths, override deltas, role mappings, conflicts and remedies.
Confirm identical defaults, task evidence, active work, documents and checkpoints.
Verify [restoration](#restore-a-failed-upgrade) in the copy, then repeat the successful rehearsal.
Before replay, recheck the live snapshot inputs, including ignored files and previously absent paths.
If anything changed, stop and repeat the preview. With approval and writers paused, replay only the
verified steps from the same starting state. Repeat all checks and [report](../INSTALL_GUIDE.md#step-5-verify-and-report).

## Restore a failed upgrade

1. Stop writers. If sync was interrupted, use the runtime that started that transaction to run
   `uv run --no-sync devkit sync --recover` first. This recovers one journal only.
   Follow its diagnostic if recovery refuses. Never force a rollback over intervening edits.
2. Compare the current paths with the recorded effects of completed steps and recovery.
   Stop on unexplained changes. Restore the affected inputs and outputs from the private snapshot,
   including modes, hooks, source pins, lock, configuration, receipt, guidance, ignored files and overrides.
   For previously absent paths withdraw only verified migration-created files.
   Leave foreign files and active work intact.
3. Restore the original `UV_PROJECT_ENVIRONMENT` value or unset it if originally absent.
   Restore the original environment at its original path or rebuild it cleanly with
   `uv sync --locked` from the restored lock.
   Repeat the inspection and compare file digests,
   modes, Git status, effective selections and workflow evidence with the original.
   Report any mismatch before resuming work.

## Remove or reinstall

For an approved withdrawal, first verify that active work can continue and no remaining workflow
needs a removed role or skill. Preserve the current state as in step 2.

```bash
uv run devkit remove development --dry-run
uv run devkit remove development
uv run devkit status --bundles
uv run devkit sync --check
```

Both entries lose receipt ownership together. Unchanged files disappear. If `ORPHAN_LEFT` names an
edited projection, report its exact path and preserve the edit. With approval, move that copy
outside host discovery for manual reconciliation. Check each host's actual skill list, including
global copies and shadows, before declaring the entries gone. Check surviving commands, retained
overrides, `specs/`, documents and `.devkit/adaptive-dev.md`.

Deselecting keeps both command groups and installed providers. To remove those too, first retain
the packages needed independently and retire paired subagent settings after saving them.
Remove `devkit-development` and its source from the actual group, relock, sync the environment and
run `uv run devkit sync` with the remaining runtime. Check its commands and receipt.
To reinstall, restore the paired dependency, source and settings, run `uv sync --locked` with
the corresponding lock and `uv run devkit add development`. Verify both entries, local deltas,
workflow bindings and the original work before resuming.
