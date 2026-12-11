---
title: "Scout state: internal evidence for PROP-dist-global-scope (Q1, Q3 ownership)"
proposal: PROP-dist-global-scope
created_at: 2026-12-11
head: 995a37a8124bc179ee9ce3b4a8047b11b4070644
---

# Scout state: user-global scope in devkit-dist

Scope: internal evidence only, read from this worktree. No external sources. Paths are relative to the worktree
root `/Users/mj/workspace/workbench/repos/devkit-wt-plan-dist-global-scope` and cited as `path:line`. Rule IDs are
`<CAP ID>#<slug>`; the slugs were confirmed with `uv run devkit docs resolve <ID>`.

## 1. Workspace discovery and the `.devkit/` precondition (Q1, Q6)

**Claim in the proposal (`docs/proposals/PROP-dist-global-scope/proposal.md:41-42`, `:65`) is only partly right.**

- `packages/devkit-dist/src/devkit_dist/features/host/services/project.py:10-17` defines `require_project(root)`.
  It raises `ArgumentError` when `root/.devkit` is not a directory. The text matches the proposal's line range.
- Its only caller is `packages/devkit-dist/src/devkit_dist/features/host/usecases/status.py:45`
  (`InspectHost.execute`). No other caller exists in `src/` (checked with `rg require_project`).
- `InspectHost` is reached from `devkit status` only through
  `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/status.py:399-401`, and only when the receipt
  records `host_hooks`. A receipt lives in `.devkit/installation.json`, so the check is effectively redundant there.
- Distribution commands do **not** require `.devkit/`:
  - `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py:146-156` (`require_project_dir`)
    checks only that the path is an existing directory and passes it to `require_devkit_root`
    (`features/project/repositories/project.py:140-166`), which is a Git top-level check, not a `.devkit/` check.
  - `sync_project` (`sync.py:1037`) then takes the project lock, and `project_lock` creates
    `.devkit/transient/` (`features/distribution/services/installation/transaction.py:235-242`). So `sync` creates `.devkit/`.
  - Test evidence: `packages/devkit-dist/tests/e2e/cli/test_standalone.py:60-62` runs `sync -w <tmp>` and reads
    `.devkit/installation.json` back.
  - Readers do not create `.devkit/`: `packages/devkit-dist/tests/integration/features/distribution/test_installation_regressions.py:301-308`
    (`status`, `get_project_listing`, `list_overrides` on a bare directory return ok and create nothing).
- Root discovery never returns "no project": `features/project/repositories/project.py:102-137`
  (`find_project_root`) returns the Git top level, else the nearest `.devkit/` ancestor stopping below `$HOME`
  (`:111-114`, `:131-134`), else `start` itself (`:137`). `adapters/cli.py:193-198` (`resolve_root`) uses it when no
  `-w` is given, so `require_project` is the only place a missing `.devkit/` is refused.
- Playbook and context readers have a stronger precondition: `features/distribution/services/installation/reading.py:28-36`
  (`synchronized_project_root`) requires `RECEIPT_PATH` to exist (`NotSynchronizedError`), not just `.devkit/`.
- Host hook dispatch (`features/host/cli.py:38-56`, hidden `devkit host hook`) uses `find_project_root` and no precondition.
- Test evidence that the precondition is refused for a host call: `packages/devkit-dist/tests/integration/features/host/test_hooks.py:411-416`
  (`InspectHost().execute(outside)` raises `ArgumentError` naming `--workspace-root`).

**Verdict for Q6:** `project.py:10-17` does require `.devkit/`, but only `InspectHost` calls it. The proposal's
statement that "Host and distribution commands require a workspace `.devkit/` directory" is inaccurate for distribution
commands (`sync`, `add`, `remove`, `status`, `override`, `config`, `context`).

## 2. CLI grammar and package ownership (Q1, boundary)

Command tree (all in `packages/devkit-dist`):

| Command | Definition | Notes |
|---|---|---|
| root group `devkit` | `packages/devkit-dist/src/devkit_dist/cli.py:182-191` (`_LazyGroup`, `lazy_commands=COMMANDS`) | built-in names: `cli.py:51-61` |
| `get-context`, `playbook`, `bundle`, `sync`, `add`, `remove`, `status`, `config`, `override` | `packages/devkit-dist/src/devkit_dist/features/distribution/cli/app.py:12-22` (tuple) | the groups and commands are in the files below |
| `sync` | `features/distribution/cli/selection.py:81` (`@click.command()`, options `--agent`, `--no-agents`, `--no-save`, `--dry-run`, `--check`, `:85-99`) | |
| `add` | `features/distribution/cli/selection.py:175` (def at `:181`) | |
| `remove` | `features/distribution/cli/selection.py:199` (def at `:205`) | |
| `status` | `features/distribution/cli/selection.py:215` (def at `:223`) | calls `InspectProject` and `ListProject` |
| `config` group, `config show`, `config template` | `features/distribution/cli/configuration.py:17-18`, `:22-25`, `:36-45` | |
| `override` group, `create/diff/accept/remove/list` | `features/distribution/cli/overrides.py:21-22`, `:26-31`, `:37-41`, `:46-50`, `:55-59`, `:65-68` | |
| `host` group (only hidden `hook`) | `features/host/cli.py:29-31`, `:34-38` | `devkit host status` was removed (`test_hooks.py:404-408`) |

Shared option: `adapters/cli.py:170-172` (`workspace_option`, `-w/--workspace-root`) and `adapters/cli.py:193-198`
(`resolve_root`). Every distribution command takes `-w` via `resolve_root`.

Global or user-level flags today: **none**. `rg` over `packages/devkit-dist/src`, `packages/devkit/src`,
`packages/devkit-core/src`, `packages/devkit-docs/src`, `packages/devkit-spec/src`, `packages/devkit-adaptive/src`,
`packages/devkit-catalog/src`, `packages/devkit-viewer/src`, `docs/architecture`, `docs/capabilities/distribution` found no
`--global`, `"-g"`, `XDG_CONFIG_HOME`, `.config/devkit`, `~/.devkit` or user-config path. The only home-directory
reads are `features/project/repositories/project.py:75` (`Path.home()` for the discovery stop) and the comment at `:113`.
Other `expanduser` hits are unrelated (`packages/devkit-spec/src/devkit_spec/features/policy/services/config.py:226`,
`packages/devkit/src/devkit_agt/features/gate/usecases/hooks/hooks.py:118`).

Name collisions for a `devkit global` group:
- `global` is not in `HARNESS_COMMANDS` (`packages/devkit-dist/src/devkit_dist/cli.py:66-75`) and not an entry point in
  `packages/devkit/pyproject.toml:22-30` (`exec`, `gate`, `generated`, `integration`, `rules`, `run`, `workflow`, `worktree`).

**Package ownership (boundary check):**
- A `devkit global ...` group needs a new module under `features/distribution/cli/` plus an entry in
  `features/distribution/cli/app.py:12-22` and/or `devkit_dist/cli.py:51-61`. Both are inside `packages/devkit-dist/`.
  No change to `packages/devkit/` is needed for the grammar itself.
- A `--global` flag on `sync`/`add`/`remove`/`status`/`override` is also inside `packages/devkit-dist/`
  (`selection.py`, `overrides.py`). No existing `--global` or `-g` option conflicts (see grep above).
- **Caveat (cross-package impact, not grammar):** `packages/devkit/` (devkit-agt, excluded by the proposal) imports
  devkit-dist internals heavily. 40 files under `packages/devkit/src` import `features.project.models.receipt`,
  `features.project.repositories.{project,receipt}`, `features.distribution.services.installation.{transaction,workspace}`
  (for example `packages/devkit/src/devkit_agt/features/gate/usecases/status.py:8`,
  `packages/devkit/src/devkit_agt/features/worktree/services/merging.py:25`,
  `packages/devkit/src/devkit_agt/bundles/authoring/bundle/rules/skill_document_size/rule.py:15`).
  Any signature or constant change in those modules (for example `load_receipt(root)`, `RECEIPT_PATH`, `find_project_root`)
  reaches devkit-agt. Additive changes keep the boundary; renames do not. The devkit-dist test support is also shared:
  `packages/devkit/pyproject.toml:75` adds `../devkit-dist/tests/support` to pytest's path.
- Within devkit-dist, 85 non-test modules import the same receipt, project, transaction or workspace modules, so
  moving constants is a wide edit even inside the package.

## 3. Transaction machinery and root (Q3, ownership)

Components and locations (all in `packages/devkit-dist/src/devkit_dist/`):

- Receipt `installation.json`: `features/project/models/receipt.py:12` (`RECEIPT_PATH = ".devkit/installation.json"`),
  reader `features/project/repositories/receipt.py:315-326` (`load_receipt(root)`: reads `root / RECEIPT_PATH`, `None`
  when absent). Required keys `:75` (`schema`, `packages`, `selection`, `assets`, `files`).
- Config and managed root constants: `features/project/models/receipt.py:14-17`
  (`CONFIG_PATH = ".devkit/config.toml"`, `MANAGED_PATH = ".devkit/managed"`, `OVERRIDES_PATH = ".devkit/overrides"`,
  `AGENTS_FILE = "AGENTS.md"`).
- Transient state constants: `features/distribution/services/installation/workspace.py:30-53`:
  `TRANSIENT = ".devkit/transient"`, `JOURNAL = ".devkit/transient/sync-journal.json"`, `LOCK = ".devkit/transient/lock"`,
  `SEEN_BUNDLES`, `DEPLOYED = ".devkit/transient/deployed.json"`, `DEVKIT_GITIGNORE = ".devkit/.gitignore"`,
  `BASELINE`, `OWNED_PREFIXES` (`:51`, from `MANAGED_PATH` and `NATIVE_DIRS`), `METADATA` (`:53`).
- Lock: `features/distribution/services/installation/transaction.py:224-257` (`project_lock(root, shared=...)`),
  backed by `devkit_core.core.locks.file_lock` (`packages/devkit-core/src/devkit_core/core/locks.py:67-89`, `O_NOFOLLOW`).
  Writers fail at once (`timeout=0.0`, `:243`); readers wait `READ_LOCK_TIMEOUT`. A reader of a project without
  `.devkit/` takes no lock (`:236-238`).
- Write-ahead journal: `transaction.py:359-397` (`apply_changes`). It writes the journal with `before`/`after` and
  `directories` (`:372-385`), applies, deletes the journal (`:394`), and calls `recover_locked` on an exception (`:391-393`).
- Recovery: `transaction.py:311-356` (`recover_locked`), which refuses a legacy journal without `directories` (`:315-316`,
  `_legacy_journal_error` `:301-307`) and any journaled path outside the recorded directories (`:325-331`).
  Entry point: `features/distribution/usecases/sync.py:1215-1222` (`RecoverProject`), reached from
  `features/distribution/cli/selection.py:137`.
- Atomic replacement: `transaction.py:206-216` (`replace_file`) calls `devkit_core.core.files.atomic_write_bytes`
  (`packages/devkit-core/src/devkit_core/core/files.py:51-75`: temporary sibling, `fchmod`, `fsync`, `os.replace`).
- Pre-flight writable check: `transaction.py:156-184` (`require_writable`), which refuses a file where a directory must be
  (`blocked_parent`, `:109-122`) and a directory holding anything else (`:173-182`).
- Ownership and collision: `features/distribution/usecases/sync.py:256-291` (`_Conflicts.check`) raises one
  `ConflictError` (`SYNC_CONFLICT`, `features/distribution/models/errors.py:89-92`) naming `unowned` and `edited` paths
  and the `AGENTS.md` block. The classification is in `sync.py:294-343` (`_plan_managed_files`): a file the receipt or
  `deployed.json` records and that is edited is `edited`; an existing file nothing records is `unowned` (`:324-326`),
  unless identical to the desired content (adopted, `:339`).
- Stray files: `sync.py:203-221` (`stray_managed_files`), reported, never deleted.
- Receipt-derived state: `sync.py:967-983` (`read_deployed`, filters names through `owned_prefix` and `METADATA`) and
  `sync.py:995-1005` (`_record_deployed`).
- Sync entry: `sync.py:1010-1061` (`sync_project`): `require_project_dir` (`:1037`), `project_lock` (`:1039`),
  `local_render.inputs(root)` (`:1040`), `commit_locked` (`:1042`). `commit_locked` starts at `sync.py:1064`.
  Post-sync extensions run after the lock is released (`:1054-1060`).
- Git coupling inside the transaction path (matters for a non-Git global root):
  - `sync.py:1009` `@repository_facts()` memoizes Git queries for the run.
  - `features/distribution/services/installation/local_render.py:87-93` (`require_ignored`) returns early outside Git
    (`git_toplevel(root) is None`) and otherwise checks tracked and ignored state.
  - `sync.py:1177` (`tracked_changes`) runs only when `git_toplevel(root)` is set.
  - `features/project/repositories/project.py:140-166` (`require_devkit_root`) refuses a directory inside a Git work tree
    that is not the top level, with `ArgumentError` (`--workspace-root`).

### Root: passed in or derived?

- **Passed in everywhere.** Every use case and transaction primitive takes `root: Path`:
  `sync_project(root, ...)` (`sync.py:1010-1013`), `commit_locked(root, ...)` (`:1064-1067`),
  `project_lock(root, ...)` (`transaction.py:224`), `apply_changes(root, changes)` (`:359`), `recover_locked(root)` (`:311`),
  `atomic_write(root, name, content)` (`:219`), `checked_path`, `project_path`, `owned_path`, `snapshot` (`workspace.py:83-130`),
  `read_deployed(root)` (`sync.py:967`), `load_receipt(root)` (`receipt.py:315`), `read_project_config(root)`
  (`features/project/repositories/project.py:185-192`).
- **Relative to root, but the relative names are repo-shaped literals.** The `.devkit/...` strings above are joined to
  `root`. A user-global root such as `~/.config/devkit/` would need them relative to a state directory, or a second root
  with different constants. Destinations are repo-shaped too: `NATIVE_DIRS` (`features/distribution/models/settings.py:8-12`)
  holds repo-relative skill and subagent directories, and `PROTECTED_ROOTS` (`:19`) names `.devkit`, `.git` and
  the native roots. `OWNED_PREFIXES` (`workspace.py:51`) and `owned_path` (`:115-119`) are derived from them.
- **Assessment (moderate, not one line):** the root is already a parameter, so the transaction, lock, journal, atomic
  replacement and conflict code (`transaction.py`, `sync.py:256-343`) need no change for a second root. The work is:
  1. A scope object (root, state directory, owned-prefix set, destination set) replacing the module constants in
     `workspace.py:30-53` and `models/receipt.py:12-17` for the global case, without changing the workspace values.
  2. A global owned-prefix and protected-root set (`workspace.py:51`, `settings.py:8-19`) so `owned_path` accepts
     `~/.claude/skills/...` style paths and refuses others.
  3. Skipping or replacing Git-only steps (`sync.py:1009`, `:1177`, `local_render.py:87-93`) and the
     `require_devkit_root` Git check (`project.py:140-166`) for a root outside a repository.
  4. Literal `.devkit/` strings in messages and commands (for example `sync.py:530`, `:869`, `:908`, `:1133`, and
     `features/host/usecases/runner.py:63-65`) need a scope-aware form.
  - The blast radius is set by item 1: 85 devkit-dist modules and 40 devkit-agt modules import these constants
    (section 2 caveat).

## 4. Symlinks at a destination (Q3)

Current behavior: **refused, neither followed nor replaced.**

- `features/distribution/services/installation/workspace.py:56-80` (`_unlinked_path`) walks each component with `lstat`.
  A symbolic link at any component, including the last one (dangling included), raises `UnsafeWorkspaceError`
  (`deployment symlink: <name>`, `:76-77`). A missing component stops the walk (`:69-70`).
- `checked_path` (`:83-88`) is the gate for reads and writes. `project_path` (`:97-112`) and `owned_path` (`:115-119`)
  build on it. `snapshot` (`:126-130`) and `directory_at` (`:91-94`) use it too, so pre-flight refuses the symlink before
  any write.
- Error class: `UnsafeWorkspaceError` (`features/distribution/models/errors.py:171-174`, code `WORKSPACE_UNSAFE`),
  not `SYNC_CONFLICT`. So a legacy `../setup-scripts` symlink at a skill path produces `WORKSPACE_UNSAFE` and blocks the
  whole sync until the user removes it. The sync never replaces it.
- Tests: `packages/devkit-dist/tests/integration/features/distribution/test_installation_regressions.py:101-115`
  (symlinked override directory refused before any write, `deployment symlink`), `:118-128`
  (`checked_path` refuses any symlink, even dangling), `:311-318` (`status` reports a symlinked managed file in
  `files.unsafe` and an error `WORKSPACE_UNSAFE`).
- `AGENTS.md` symlink: `docs/capabilities/distribution/CAP-DIST-workspace-ownership.md:116-117` (sync stops with
  `WORKSPACE_UNSAFE` while the block is managed). With `guidance_block = false` the symlinked file is left alone
  (`packages/devkit-dist/tests/integration/features/distribution/test_workspace_safety.py:91-99`).
- The proposal's Q3 asks how to handle pre-existing user-global symlinks "without touching unrelated `$HOME` skills".
  The current code already gives the "never follow, never replace" half. It does not separate a legacy devkit-created
  link from a user's own link: both are `WORKSPACE_UNSAFE`. Telling them apart needs a new rule (for example, adopting a
  link whose target resolves into the devkit state root). That is a design choice, not existing behavior.

## 5. Pruning of retired assets (Q3)

- Unchanged file no longer desired (retired or renamed upstream): `sync.py:318-342` (`_plan_managed_files`). A recorded
  file that still matches its signature falls through to a `None` change (removal) at `:339-342`. The `remove`
  action is recorded at `:341`.
- Edited file no longer desired: kept on disk, dropped from the receipt, and reported as `ORPHAN_LEFT`
  (`sync.py:330-337`, `OrphanLeftNotice` `features/distribution/models/errors.py:238-242`).
- Directory pruning after a removal: `transaction.py:395-397` calls `prune_empty_parents`, which only prunes directories
  under an owned prefix (`:71-79`), so `.claude/skills/<id>/` goes and `.claude/skills/` stays
  (`docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md:418-422`).
- Inconsistency to note: `CAP-DIST-workspace-ownership#user-modifications` (`CAP-DIST-workspace-ownership.md:83-87`)
  says a no-longer-desired file "stays on disk ... the user deletes or moves it", but `sync.py:339-342` removes an
  unchanged one. The doc's last bullet (`:87`, "MUST delete only files byte-for-byte identical") matches the code.

## 6. Normative rules that a second (user-global) root would affect

Rule IDs confirmed with `uv run devkit docs resolve <ID>` (the `line=` values are from the tool output).

### `CAP-DIST-sync-and-transactions` (`docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md`)

| Rule ID | Line | Why it is affected |
|---|---|---|
| `CAP-DIST-sync-and-transactions#pre-flight` | 392 | Pre-flight ownership and collision checks; scope becomes global root plus global destinations. |
| `CAP-DIST-sync-and-transactions#project-lock` | 398 | Names `.devkit/transient/lock` and the readers "in a project without `.devkit/`" rule (`:402`); a global lock path is new. |
| `CAP-DIST-sync-and-transactions#write-ahead-journal` | 405 | Names `.devkit/transient/sync-journal.json`; global journal needs its own path. |
| `CAP-DIST-sync-and-transactions#atomic-replacement` | 416 | Mechanism unchanged; the eligible destinations change. |
| `CAP-DIST-sync-and-transactions#directory-pruning` | 418 | Prunes "up to its owned prefix"; global owned prefixes (`~/.claude/skills/...`) must be defined. |
| `CAP-DIST-sync-and-transactions#recovery` | 423 | `devkit sync --recover` names the project; a global recover command needs a defined surface (see `ADR-prune-dist-cli-surface`). |

Non-rule sections in the same document that a second root touches (cite by section, not by ID):
- §1 "The Installation Receipt" (`:18-114`): "committed to Git" (`:20`), "holds no absolute paths or timestamps" (`:110`),
  `files` may only name managed or projected destinations (`:112-114`). A global receipt is not committed, and global
  destinations are home-absolute or home-relative, so both statements need a global case.
- §3 heading (`:383`) and the Readiness Gate (`:539`), which names `sync --check` as the workspace readiness gate.
- §2 "Project Configuration (`.devkit/config.toml`)" (`:129-146`): the global config is a second file with its own schema.
  The proposal's `config.toml` in `~/.config/devkit/` would need its key list defined (`:142-146`).

### `CAP-DIST-workspace-ownership` (`docs/capabilities/distribution/CAP-DIST-workspace-ownership.md`)

| Rule ID | Line | Why it is affected |
|---|---|---|
| `CAP-DIST-workspace-ownership#project-configuration-devkit-config-toml` | 51 | "Owned by the developer"; a global config needs the same ownership statement. |
| `CAP-DIST-workspace-ownership#managed-assets-devkit-managed-bundle` | 60 | `.devkit/managed/<bundle>/` is repo-only; a global managed root is new. |
| `CAP-DIST-workspace-ownership#native-projections` | 64 | "copied or rendered files in agent directories" are repo-relative; global `$HOME` projections (per-host `GLOBAL_NATIVE_DIRS`) are new. |
| `CAP-DIST-workspace-ownership#foreign-files` | 66 | Ownership rule: unowned collision is `SYNC_CONFLICT`; a global root needs the same rule over `$HOME` paths. Symlinks are `WORKSPACE_UNSAFE` (section 4). |
| `CAP-DIST-workspace-ownership#user-modifications` | 75 | Edited, stale and orphan semantics; needs the global case, including the `deployed.json` stale-file record. |
| `CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md` | 88 | Root `AGENTS.md` block: not projected globally per the proposal's non-goals (`proposal.md:79-80`). Stated for the exclusion. |
| `CAP-DIST-workspace-ownership#seeded-files-write-once-scaffolding` | 123 | Seeded files: not in global scope per the proposal (`proposal.md:80`). Stated for the exclusion. |
| `CAP-DIST-workspace-ownership#git-policy` | 140 | "A project MUST commit `.devkit/...`" and the `PROJECTION_NOT_IGNORED` and `PROJECTION_TRACKED` diagnostics (`:146-151`) are Git-specific; a global root has no Git. |

Non-rule text in `CAP-DIST-workspace-ownership` affected: §2 host-hook lead paragraph (`:45-49`) and the intro of §2
(`:43-44`).

### `ARCH-05-4-distribution-components` (`docs/architecture/ARCH-05-4-distribution-components.md`)

- §1 principles 4 and 5 (`:27-30`): explicit ownership and transactional integrity, both stated for "the project" and
  "the sync", i.e. a single root.
- §2 diagram (`:58-60`): `.devkit/installation.json`, `.devkit/managed/<bundle>/`, `.devkit/transient/` as the
  workspace units.
- Text (`:66-69`): "Git-tracked project configuration" and "Git-tracked receipt". A global receipt is not Git-tracked.
- `ARCH-05-4` has no rule IDs in the `CAP` style; cite it by document ID and section.

### Adjacent (not in the proposal's named CAPs, but affected by the native `NATIVE_DIRS` change)

- `CAP-DIST-agent-projections.md:79`, `:112`, `:211` cite `CAP-DIST-workspace-ownership` and
  `CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md`. The projection rules that feed `NATIVE_DIRS` live here.

## 7. Inbound referrers (Q5)

Commands run from the worktree with `uv run devkit docs refs <ID> --direction in --limit 200`; `unset VIRTUAL_ENV` was
run first. Totals come from the paged header on the first call (`--limit 20`).

### `CAP-DIST-sync-and-transactions` (total 131)

Non-spec, ID-bearing referrers (path:line where a mention was located):
- `ARCH-05-4-distribution-components` (`docs/architecture/ARCH-05-4-distribution-components.md:68-69`)
- `ADR-prune-dist-cli-surface` (`docs/decisions/2026-12/20261210-prune-dist-cli-surface.md:67-83`, Readiness Gate and recovery)
- `ADR-remove-execution-render-dimension`, `ADR-package-ownership-and-release-version`, `ADR-subagent-levels`
  (`docs/decisions/2026-11/20261102-subagent-levels.md:76`), `ADR-configuration-language-and-rendering`,
  `ADR-local-and-pull-request-integration`, `ADR-mcp-runtime-and-shared-artifacts`, `ADR-namespace-steering-directories`, `ADR-remove-mcp-surface`
- `CAP-DIST-agent-projections` (`docs/capabilities/distribution/CAP-DIST-agent-projections.md:252`),
  `CAP-DIST-content-packages` (`:95`, `:100`, `:156`, `:182`), `CAP-DIST-context-and-playbooks` (`:46`, `:60`),
  `CAP-DIST-manifest-spec` (`:63`, `:159`, `:259`, `:264`, `:272`), `CAP-DIST-in-repo-bundles` (`:158`)
- `CAP-GATE-commit-gates` (`docs/capabilities/gate/CAP-GATE-commit-gates.md:19`, `:26`), `CAP-DLV-deep-research` (`docs/capabilities/delivery/CAP-DLV-deep-research.md:167`), `CAP-DLV-project-policy` (`docs/capabilities/delivery/CAP-DLV-project-policy.md:309`)
- `DOMAIN-override-lifecycle` (`docs/domain/distribution/DOMAIN-override-lifecycle.md:7`, `:16-24`, `:70-72`),
  `DOMAIN-bundle-selection-and-installation` (`docs/domain/distribution/DOMAIN-bundle-selection-and-installation.md:7`, `:47`)
- `DESIGN-distribution-file-directory-replacement` (`docs/designs/distribution/DESIGN-distribution-file-directory-replacement/design.md:8`, `:29`, `:53-60`)
- `OPS-distribution-sync` (`docs/operations/OPS-distribution-sync.md:17-40`), `OPS-host-hook-dispatch-routing` (`docs/operations/OPS-host-hook-dispatch-routing.md:31`, `:46`)
- `UC-snapshot-bundle-sources` (`docs/usecases/distribution/UC-snapshot-bundle-sources.md:13`)
- `ARCH-08-2-resource-taxonomy` and `ADR-document-system` (`docs/decisions/2026-11/20261102-document-system.md:83`) mention the journal and lock
- `SPEC-dist-global-scope` (`docs/proposals/PROP-dist-global-scope/proposal.md:63`)
- Remaining referrers are `PLAN-`, `SPEC-`, `REC-`, `TASKS-`, `FB-`, `PROP-*-target` and `MAT-` documents under `specs/`
  and `docs/materials/` (listed by `devkit docs refs`; not individually cited here).

### `CAP-DIST-workspace-ownership` (total 74)

Non-spec, ID-bearing referrers:
- `ADR-document-system`, `ADR-namespace-steering-directories`, `ADR-package-ownership-and-release-version`,
  `ADR-skill-context-prerequisite-switch`, `ADR-steering-documents` (`docs/decisions/2026-11/20261102-steering-documents.md:130`)
- `ARCH-08-2-resource-taxonomy` (`docs/architecture/ARCH-08-2-resource-taxonomy.md`)
- `CAP-DIST-agent-projections` (`:79`, `:112`, `:211`), `CAP-DIST-context-and-playbooks` (`:26`, `:56`),
  `CAP-DIST-manifest-spec` (`:73`, `:80`), `CAP-DLV-deep-research` (`:167`)
- `DOMAIN-override-lifecycle`, `UC-snapshot-bundle-sources`, `SPEC-dist-global-scope`
  (`docs/proposals/PROP-dist-global-scope/proposal.md`)
- Remaining referrers are `SPEC-`, `PLAN-`, `REC-`, `FB-` and `PROP-*-target` documents under `specs/`.

### `ARCH-05-4-distribution-components` (total 26)

Inbound referrers: `ADR-package-ownership-and-release-version`, `ARCH-08-2-resource-taxonomy`,
`DESIGN-distribution-file-directory-replacement` (`docs/designs/distribution/DESIGN-distribution-file-directory-replacement/design.md:54`),
`SPEC-dist-global-scope` (`docs/proposals/PROP-dist-global-scope/proposal.md:63`), `MAT-subagent-move-evidence`, and
`PLAN-`/`SPEC-`/`REC-`/`PROP-*-target` documents under `specs/`.

The proposal's ARCH reference is `ARCH-05-4-distribution-components` (exact ID, resolves to
`docs/architecture/ARCH-05-4-distribution-components.md`, status `active`). No ID correction was needed.

## 8. Unverified areas and assumptions

- Rule slugs are derived from bold labels using lowercase words joined by `-` and punctuation removed. Each slug used in
  section 6 resolved with `devkit docs resolve`. Sections with no bold label (for example the receipt §1, the
  Readiness Gate and the shared development approach) have no rule ID and are cited by section.
- The `ADR` inbound list is complete only as far as the `devkit docs refs --limit 200` output shows; the sync list total
  is 131 and I did not page beyond what the tool printed.
- I did not check manifest eligibility (`rule`, `workflow`, `gate`, `hook`, `seeded`, `context_prerequisite`) against
  the existing `AdvisoryError` codes. That is the Q3 "exact contract" half; it needs a separate read of
  `features/distribution/models/errors.py` and the manifest validation in `features/distribution/services/bundles/manifest.py`.
- I did not verify Antigravity, Codex or Claude Code global discovery paths (Q2). That is external and out of this scout's internal scope.
- I did not run `just test-dist` or the devkit-dist tests. Test references are read from the test files, not executed.
- Symlink handling for a `$HOME` root where `~/.claude` itself is a symlink (common with dotfile managers) follows
  `workspace.py:76-77`: the whole path is refused. This is inferred from the code, not tested.
- Reads: everything was read from this worktree, plus `devkit` commands run inside it. No file outside the worktree
  was read. The `devkit get-context spec` output was consumed as-is.
