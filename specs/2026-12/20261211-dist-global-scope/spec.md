---
id: SPEC-dist-global-scope
title: User-Global Asset Synchronization Scope in devkit-dist
summary: Add an isolated, receipt-tracked user-global distribution scope to devkit-dist with per-host HOME projections, standalone asset-kind guards, global subagent contract headers, and overlap notices.
status: in-progress
created: 2026-12-11
related_capabilities: [CAP-DIST-global-scope, CAP-DIST-agent-projections, CAP-DIST-sync-and-transactions, CAP-DIST-workspace-ownership, CAP-DIST-manifest-spec]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-dist-global-scope] User-Global Asset Synchronization Scope in devkit-dist

## 1. Problem Statement & Motivation

Handed off from proposal PROP-dist-global-scope on 2026-12-11 (decision `ADR-dist-global-scope-root`).
- **Preserved Materials**: `docs/materials/2026-12/20261211-dist-global-scope`
- Target Docs Blueprint: `PROP-dist-global-scope-target` (Living Spec targets for this plan and reconcile.md)

### Background & Hypothesis

Evidence is pinned at HEAD `995a37a81` of `plan-dist-global-scope`; scout returns are historical Git `038e9dbef5a257f27343b9a7bac3920173954915:docs/proposals/PROP-dist-global-scope/envelopes/scout-01.yaml` to
`scout-03.yaml` with detail in `materials/20261211-dist-global-scope-scout-{state,projection,hosts}.md`.

`devkit-dist` currently operates only on project workspaces:

1. **Workspace-rooted layout and repository-relative projections**:
   - Every distribution path is a `.devkit/`-relative or repository-relative literal: the receipt, config, managed
     and overrides paths (`packages/devkit-dist/src/devkit_dist/features/project/models/receipt.py:12-17`), the
     transient lock, journal and deployed record (`packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/workspace.py:30-53`)
     and the per-host `NATIVE_DIRS`, where Codex and Antigravity share `.agents/skills`
     (`packages/devkit-dist/src/devkit_dist/features/distribution/models/settings.py:6-12`, `CAP-DIST-agent-projections`).
     The transaction services already take the root as a parameter.
   - Sync, add, remove and status do not require an existing `.devkit/` (sync creates it); `require_project` in
     `packages/devkit-dist/src/devkit_dist/features/host/services/project.py:10-17` guards only host-hook
     inspection. Sync does require a directory that can be a devkit root: outside Git or at a Git top level
     (`packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py:146-156`).
   - Nothing in the repository reads `XDG_CONFIG_HOME`, `~/.config/devkit` or `~/.devkit`; project discovery stops at
     the home directory and refuses to claim a stray `~/.devkit`
     (`packages/devkit-dist/src/devkit_dist/features/project/repositories/project.py:75,111-114`).
2. **Unmanaged `$HOME` symlinking in the external setup scripts**:
   - The setup scripts' `modules/agents/skills/install.sh:201-228` link each skill into `~/.gemini/config/skills`,
     `~/.claude/skills` and `~/.codex/skills` (`ln -sfn`, moving a real directory aside to `.bak`) with no receipt,
     journal or prune path, so retired or renamed skills leave dangling links. `~/.codex/skills` is not a documented
     Codex user skills location (`docs/materials/2026-12/20261211-dist-global-scope/20261211-dist-global-scope-scout-hosts.md`).
3. **Workspace-relative `Role contract:` header**:
   - `packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py:187-196` prefixes every
     projected subagent prompt with ``Role contract: `.devkit/managed/<bundle>/subagents/<role>.md`.`` The projected
     body already inlines the contract, so in a repository without `.devkit/` the header is a dangling citation, not
     a missing procedure.
4. **Cross-host Global/Local precedence** (official documentation, retrieved 2026-12-11):
   - *Claude Code*: project subagents (`.claude/agents/`) win over user subagents (`~/.claude/agents/`); personal
     skills (`~/.claude/skills/`) win over project skills (`.claude/skills/`), below enterprise skills, so a personal
     copy shadows a project skill and its project overrides.
   - *Codex*: user skills live at `$HOME/.agents/skills`, personal agents at `~/.codex/agents/`; no precedence between
     user and repository copies is documented for either kind, and two same-named skills both appear in skill
     selectors.
   - *Antigravity*: global skills at `~/.gemini/config/skills/`, global agents at `~/.gemini/config/agents/`; no
     precedence between workspace and global copies is documented.

**Hypothesis**: Adding an isolated, receipt-tracked user-global scope to `packages/devkit-dist`, with per-host
`$HOME` destinations, eligibility guards refusing project-bound assets, a resolvable global `Role contract:`
citation and a cross-scope overlap notice, will let personal standalone skills and subagents be managed
transactionally across every repository while workspace sync (`CAP-DIST-sync-and-transactions`) and `just test-dist`
stay unchanged.

## 2. User Stories

- **US-1**: As a developer, I want to install my personal standalone skills and subagents once with
  `devkit add --global` and `devkit sync --global`, so that every repository on my machine sees them through each
  host's user asset directory, with a receipt, pruning and recovery instead of hand-made links.
- **US-2**: As a bundle author, I want to mark exactly which skills and subagents work outside a devkit workspace
  (`global_eligible = true`), so that a project-bound asset is never installed into my home directory by mistake.
- **US-3**: As an agent working in a repository, I want workspace `devkit sync` and `devkit status` to tell me when a
  skill is installed both in the repository and globally, so that I know which copy a host may load.
- **US-4**: As a maintainer, I want workspace synchronization, its tests and `just test-dist` to behave as before and
  never read my real global installation during tests.

No existing use case changes: `UC-adopt-in-an-existing-repository` covers repository adoption, which global scope
leaves unchanged.

## 3. Non-Goals

1. **Scope Excluded**: extracting `devkit-essential` bundles, marking any shipped bundle `global_eligible` or retiring
   `devkit-catalog:maintenance` (owned by `PROP-essential-package` and each bundle's package).
2. **Scope Excluded**: `devkit-dispatch`, `devkit codex`, `orchestrate-codex`, changes to the external setup scripts
   and removal of their legacy links (owned by `PROP-dispatch-package`).
3. **Scope Excluded**: writing user-level host configuration, permissions, credentials, notification hooks or
   `~/.gemini/GEMINI.md`; the host configuration boundary of `CAP-DIST-agent-projections` stays.
4. **Scope Excluded**: projecting guidance blocks, bundle constitutions, seeded documents, `instruction`,
   `playbook`, `rule`, `workflow`, `gate` or `hook` assets into the home directory.
5. **Scope Excluded**: global overrides and `devkit config --global` (user decision `q2`).
6. **Scope Excluded**: adopting, repairing or deleting files devkit does not own in host directories, legacy links
   included.
7. **Scope Excluded**: a default install scope per preset; global installation is always an explicit `--global`.
8. **Scope Excluded**: rewriting skill bodies that name `.devkit/managed/` paths; `global_eligible = true` is the
   author's statement that the body is standalone.

## 4. Acceptance Criteria & Behavioral Contracts

The home directory below is the one `Path.home()` names; tests use an isolated one. "Destinations" are the six
entries of the D3 table. Error advisories exit `2`, `--check` findings exit `1`.

### [AC-01] Global sync deploys eligible assets to every host's user directory
- **Given** an isolated home whose `.config/devkit/config.toml` selects a fixture bundle with an eligible skill
  `alpha`, an eligible contract subagent `helper` (supported on all three hosts) and an unseeded document, and
  `XDG_CONFIG_HOME` set to another directory
- **When** `devkit sync --global` runs from a directory that is not a devkit workspace
- **Then** it exits `0` and the home holds `.claude/skills/alpha/SKILL.md`, `.agents/skills/alpha/SKILL.md`,
  `.gemini/config/skills/alpha/SKILL.md`, `.claude/agents/helper.md`, `.codex/agents/helper.toml`,
  `.gemini/config/agents/helper.md` and the managed copies under `.config/devkit/managed/<bundle>/`
- **And** `.config/devkit/installation.json` records every written file by its path relative to the home directory,
  nothing is written under `XDG_CONFIG_HOME` or the current directory, and no `AGENTS.md` (constitution or guidance
  block) is written anywhere
- **And** narrowing `agents` in the global `config.toml` to `["claude-code"]` and syncing again removes the Codex
  and Antigravity copies.

### [AC-02] `--global` refuses incompatible flags
- **Given** any home
- **When** `--global` is combined with `--workspace-root`, or `devkit sync --global` with `--locked`
- **Then** the command exits `2` with `ARGUMENT_INVALID` naming both flags and writes nothing; `--check`,
  `--recover`, `--dry-run`, `--agent`, `--no-agents`, `--preset` and `--no-save` stay accepted on `sync --global`
  with the exclusivity they have without `--global`.

### [AC-03] Ineligible selections are refused before any write
- **Given** a global selection that would deploy an `instruction`, a seeded document, a skill or subagent without
  `global_eligible = true`, or an eligible skill that would receive a generated context prerequisite
- **When** `devkit sync --global` or `devkit add --global <bundle>` runs
- **Then** it exits `2` with `GLOBAL_ASSET_INELIGIBLE` naming each `<bundle>:<asset>` with its reason, writes no
  file other than the installation lock (`.config/devkit/transient/lock`, as a workspace writer takes it) and
  leaves the global `config.toml` byte-identical (absent when it was absent).

### [AC-04] Global selection is explicit and carries no workspace-only content
- **Given** an installed bundle with `auto_select = true` that the global `config.toml` does not name
- **When** `devkit sync --global` runs
- **Then** that bundle is not deployed and no auto-selection or unselected-bundle notice is reported; no guidance
  block and no bundle constitution is deployed for a selected bundle; no Git, ignore or post-sync extension check
  runs (a home directory that is not a Git repository succeeds).

### [AC-05] Global configuration accepts only its tables
- **Given** a global `config.toml` holding a table other than `[presets]`, `agents`, `[bundles]` variables,
  `[subagents]`, `[presentation]` (and the `schema` key)
- **When** `devkit sync --global` or `devkit status --global` runs
- **Then** it exits `2` with `CONFIG_INVALID` naming the table.

### [AC-06] `add --global` and `remove --global` maintain the global selection
- **Given** an isolated home without a global installation
- **When** `devkit add --global <bundle>` runs, then `devkit remove --global <bundle>`
- **Then** the first creates the global `config.toml` naming the bundle and deploys it; the second removes the entry,
  deletes every unchanged owned file and the asset directories left empty, and keeps the host directories
  (`.claude/skills`, ...) and any unrelated entry in them; `--dry-run` on either writes nothing.

### [AC-07] Global ownership follows the workspace rules with global-only fixes
- **Given** a global destination occupied by a file devkit does not own, or an owned file edited by hand
- **When** `devkit sync --global` runs
- **Then** it exits `2` with `SYNC_CONFLICT` naming the paths and writes nothing; the edited-file fix offers only
  restoring or deleting the edited file and running `devkit sync --global`, and names no `devkit override` command
- **And** an edited file the selection no longer deploys is left in place with an `ORPHAN_LEFT` warning.

### [AC-08] Symbolic links below the home directory stop the sync
- **Given** a symbolic link at `.claude/skills/<id>` (a legacy setup-script link) and at `.config` under the home
- **When** `devkit sync --global` runs
- **Then** it exits `2` with `WORKSPACE_UNSAFE` naming every linked path, writes nothing and leaves both links in
  place.

### [AC-09] Global transactions lock, journal, check and recover
- **Given** a global sync interrupted after its journal was written under `.config/devkit/transient/`
- **When** `devkit sync --global` runs, then `devkit sync --global --recover`
- **Then** the first exits `2` with `TRANSACTION_PENDING` whose fix is `devkit sync --global --recover`, and the
  second restores the files and prints `[RECOVER: files=<n>]`
- **And** `devkit sync --global --check` exits `1` with `NOT_SYNCHRONIZED` while a change is planned and `0` once
  synchronized; `--check` and `--dry-run` write no file other than the shared lock and create no state directory
  when it is absent (`test_no_configuration_means_nothing_to_do`, the AC-03 cases); every devkit command an
  advisory names at global scope is the bare `devkit <verb> --global ...` form.

### [AC-10] Global subagent projections cite their absolute managed contract
- **Given** a globally synchronized contract subagent `helper` of bundle `<bundle>`
- **When** its Claude Code projection is read
- **Then** its prompt starts with ``Role contract: `<home>/.config/devkit/managed/<bundle>/subagents/helper.md`.``
  with the home directory expanded, that file exists, the inlined body is unchanged, and a workspace projection of
  the same subagent still cites `.devkit/managed/<bundle>/subagents/helper.md`.

### [AC-11] Workspace sync and status report skills installed in both scopes
- **Given** a global receipt recording `.claude/skills/alpha/...` and `.gemini/config/skills/beta/...`, and a
  workspace deploying skills `alpha` and `beta` for Claude Code and Codex
- **When** workspace `devkit sync`, `devkit sync --check` or `devkit status` runs
- **Then** the result carries exactly one `GLOBAL_SKILL_OVERLAP` NOTICE naming `alpha` and `beta`, and the exit code
  is what it is without a global installation; a subagent deployed in both scopes is not named
- **And** with the global receipt absent, unparsable or behind a symbolic link the result carries no such notice and
  nothing else changes.

### [AC-12] A global sync with an older bundle reports the downgrade
- **Given** a global receipt recording bundle version `0.2.0` and a running environment providing `0.1.0`
- **When** `devkit sync --global` runs
- **Then** it proceeds (exit `0`) and carries one `GLOBAL_BUNDLE_DOWNGRADE` NOTICE naming the bundle, both versions
  and the environment running `devkit`, and no command.

### [AC-13] `status --global` reports only the global installation
- **Given** a global installation with one owned file deleted by hand
- **When** `devkit status --global` runs outside any workspace
- **Then** it exits `1`, its JSON holds `receipt`, `schema`, `selection`, `files` (the deleted path under
  `missing`), `pending_journal`, `tool`, `errors` and `notices` and none of `guidance_block`, `seeded`,
  `override_drift`, `host_hooks` and `opted_out`; `devkit status --global --bundles` lists installed bundles with
  their global selection state.

### [AC-14] `global_eligible` is a validated manifest key
- **Given** a bundle manifest
- **When** an asset of kind `skill` or `subagent` sets `global_eligible = true`, another kind sets it, or it is not a
  boolean
- **Then** the first loads (default `false` when absent) and the other two fail `devkit bundle validate` and
  discovery with `BUNDLE_INVALID`.

### [AC-15] Workspace behavior and test isolation hold
- **Given** the repository test suites
- **When** `just test-affected` and `just test-dist` run (the latter without devkit-agt)
- **Then** they pass with the workspace sync, status and transaction contracts unchanged apart from AC-11, and every
  pytest run through the root configuration, `scripts/module.sh` or `scripts/dist_only.sh` loads the isolation plugin
  so in-process workspace sync and status read an isolated home's global receipt, not the developer's.

### [AC-16] The built-wheel smoke covers global scope
- **Given** the dist-only consumer of `tests/e2e/smoke.sh` with a fixture content wheel whose bundle has an eligible
  skill and subagent
- **When** the smoke's global section runs every `devkit` call with an isolated `HOME` and the pinned `UV_CACHE_DIR`
- **Then** it verifies sync, prune, recovery, the eligibility refusal, the contract citation and the overlap notice.

## 5. Assumptions

1. A global sync with no global `config.toml` deploys nothing and writes no file (no receipt for an empty
   installation that never existed); `devkit add --global` creates the file. An existing receipt is reconciled as
   usual (its files pruned).
2. The global `config.toml` that `add --global` creates holds only `schema` and the edited entries, without the
   workspace's commented template: the workspace template documents tables the global file refuses.
3. "Generated context prerequisite" is the one devkit prepends to a skill of a bundle that declares a constitution,
   instructions or context documents, unless the skill sets `context_prerequisite = false`; an eligible skill of such
   a bundle must therefore set it to `false`.
4. The home directory is `Path.home()` unresolved; only components below it are checked for symbolic links, so a
   home reached through a link (for example `/home` on some systems) is accepted.
5. The overlap read takes no lock: devkit replaces the receipt atomically, so a concurrent global sync yields either
   receipt, and the notice is advisory.
6. "The environment running `devkit`" is the Python prefix (`sys.prefix`) of the running interpreter.
7. `status --global` keeps the `stale` file state of the workspace report: the global deployed record lives under
   `.config/devkit/transient/`.
8. The isolation plugin replaces the home lookup in-process; subprocess tests that exercise global scope set `HOME`
   themselves, and existing subprocess tests that run workspace sync are not covered (D9).

## 6. Agreed Design (from the proposal)

The decisions below were accepted with the proposal (`ADR-dist-global-scope-root`); they are the contract the
acceptance criteria above test. Line numbers are at the proposal's evidence head.

- **D1 Grammar**: `devkit sync`, `devkit add`, `devkit remove` and `devkit status` take `--global`; it cannot be
  combined with `--workspace-root` (`ARGUMENT_INVALID`). Deciding driver: one route per question
  (`ADR-prune-dist-cli-surface`); a `devkit global` group would restate four verbs. The grammar stays inside
  `packages/devkit-dist` (`packages/devkit-dist/src/devkit_dist/features/distribution/cli/app.py:12-22`);
  `packages/devkit/` is untouched. Flags with `--global`:

  | Command | Accepted with `--global` | Refused (`ARGUMENT_INVALID`) |
  | --- | --- | --- |
  | `sync` | `--check`, `--recover` (with the same exclusivity as without `--global`), `--dry-run`, `--agent`, `--no-agents`, `--preset`, `--no-save` | `--locked` (the global receipt is never committed, so there is nothing to restore) |
  | `add`, `remove` | `--dry-run` | none |
  | `status` | `--bundles` | none |

  `config`, `override`, `context`, `playbook` and `bundle` get no `--global`. Every devkit command an advisory names at
  global scope (`fix`, `[DETAIL]`) carries `--global` in the bare `devkit` form, never `uv run` (a project
  environment is not the global installation's environment). Advisories whose workspace fix has no global form
  change at global scope: an edited-file `SYNC_CONFLICT` offers only the discard path (restore or delete the edited
  file, then sync), never `devkit override create`; the auto-selection notices never arise because `auto_select` is
  ignored.
- **D2 Isolated root**: the global installation lives at `~/.config/devkit/` under the home directory
  (`Path.home()`), holding `config.toml`, `installation.json`, `managed/` and `transient/` in the `.devkit/` layout.
  `XDG_CONFIG_HOME` is not read, so one home directory has exactly one global installation, lock and receipt
  (challenger-01 findings 1 and 3). The transaction root at global scope is the home directory: receipt `files` and
  asset `paths`, journal entries and the deployed record are canonical paths relative to it, and the owned prefixes
  are `.config/devkit/managed/` plus the D3 per-host asset directories (as `.devkit/managed/` is in a workspace). The section 1 receipt clauses of
  `CAP-DIST-sync-and-transactions` are edited to say paths are relative to the installation root (target-docs). Global
  mode skips the devkit-root and Git checks, Git policy, ignore checks, projection Git diagnostics and every
  post-sync and preview extension (`devkit.post_sync`, such as devkit-agt's commit-gate hooks), which have no meaning
  there. A workspace rooted at the home directory itself stays possible and shares the host destinations; ownership
  checks turn any collision into `SYNC_CONFLICT`, and this case is accepted, not refused (the workspace contract
  stays unchanged). Recorded in `ADR-dist-global-scope-root`. The transaction services take a layout value (root, state paths,
  owned prefixes, destination map); existing module constants keep their names because 40 `packages/devkit/`
  modules import these internals (scout-01 finding 4).
- **D3 Per-host destinations** (one static global map beside `NATIVE_DIRS`, relative to the home directory):

  | Agent | Skills | Subagents |
  | --- | --- | --- |
  | `claude-code` | `~/.claude/skills/<asset-id>/` | `~/.claude/agents/<asset-id>.md` |
  | `codex` | `~/.agents/skills/<asset-id>/` | `~/.codex/agents/<asset-id>.toml` |
  | `antigravity` | `~/.gemini/config/skills/<asset-id>/` | `~/.gemini/config/agents/<asset-id>.md` |

  Codex and Antigravity do not share a global skills directory, so each gets its own projection. File contents follow
  the workspace projection rules of `CAP-DIST-agent-projections` (variants, invocation settings, verbatim native
  files); `agents` in the global `config.toml` narrows the hosts as in a workspace. A missing per-host asset directory
  is created (and journaled) only for an agent in `agents` that receives an asset.
- **D4 Selection and eligibility**: global scope selects only bundles its `config.toml` names and ignores
  `auto_select`, so the running environment never adds bundles by itself. It deploys no bundle constitution and no
  guidance block (they have no consumer outside a workspace). Admitted kinds: `skill`, `subagent` and unseeded
  `document` (managed copy only). An asset is eligible when its manifest entry sets `global_eligible = true` and, for
  a skill, it receives no generated context prerequisite (decided by the user, `q1`; the flag is a new optional
  `CAP-DIST-manifest-spec` key, default `false`, valid on `skill` and `subagent` entries). A selection that would
  deploy an ineligible asset (`instruction`, `playbook`, `rule`, `workflow`, `gate`, `hook`, `guidance`, a seeded
  document, or a skill or subagent failing the criterion) is refused before any write with
  `GLOBAL_ASSET_INELIGIBLE` naming each `<bundle>:<asset>` and its reason, leaving `config.toml` unchanged
  (decided by the user, `q6`: refusal is relaxable to skipping later without breaking a caller, while the reverse
  would remove installed assets; a mixed bundle offers a global-only preset in its own package).
- **D5 Ownership and links**: global installs use the receipt-signature ownership, `SYNC_CONFLICT` for unowned or
  edited still-desired files, `ORPHAN_LEFT` for edited retired files and deletion only of unchanged owned files
  (`CAP-DIST-workspace-ownership#user-modifications`, `CAP-DIST-workspace-ownership#foreign-files`). The existing
  path guard applies unchanged below the home directory: a symlink at any component of a managed path
  (`~/.config`, `~/.claude`, `~/.claude/skills`, an asset entry or a path inside it) stops the sync with
  `WORKSPACE_UNSAFE` before any write, naming every such path (decided by the user, `q4`). A legacy setup-scripts link
  at `~/.claude/skills/<id>` therefore stops the sync, and devkit never deletes it. Unrelated entries in the host
  directories are never read or written. The user kept the copy-only and foreign-file rules over the moonshot's link mode,
  provenance markers and legacy-link adoption (`q3`).
- **D6 Role contract citation**: global subagent projections cite the absolute path of their managed contract
  (`~/.config/devkit/managed/<bundle>/subagents/<role>.md`, with the home directory expanded); the inlined body is
  unchanged. Bundle role files are kept under the global `managed/` so a caller can pass their absolute path.
- **D7 Overlap notice** (decided by the user, `q5`): workspace `devkit sync` (including `--check`) and
  `devkit status` read `~/.config/devkit/installation.json` read-only when it exists and parses, and add one NOTICE
  `GLOBAL_SKILL_OVERLAP` naming each skill ID deployed in both scopes in directories one host reads: workspace
  `.claude/skills/<id>` with `~/.claude/skills/<id>` (Claude Code, where the personal copy wins), workspace
  `.agents/skills/<id>` with `~/.agents/skills/<id>` (Codex) or with `~/.gemini/config/skills/<id>` (Antigravity). The
  match uses the receipts' recorded paths, not their `agents` selections (challenger-01 finding 7). Subagents are
  excluded: Claude Code documents that the project copy wins, and the milestone motivates the notice by skill
  shadowing. The overlap read parses only the global receipt's recorded paths, with no on-disk check of global files,
  and a global receipt that is absent, unparsable or unsafe to read (any `RECEIPT_INVALID` or `WORKSPACE_UNSAFE` from
  reading it) adds nothing and fails nothing. Global sync and status read no workspace.
- **D8 Configuration**: the global `config.toml` accepts `[presets]`, `agents`, bundle variables, `[subagents]` and
  `[presentation]` of the workspace schema; any other table is refused with `CONFIG_INVALID`. It is maintained by
  `add --global` and `remove --global` or by hand.
- **D9 Verification**: `just test-dist` stays standalone without `devkit-agt`. One pytest plugin in
  `packages/devkit-dist/tests/support/` isolates the global home directory, so workspace sync and status tests in any
  package never read a developer's real global receipt, without changing the Git or uv configuration the tests use.
  It is loaded with `-p` by the root `pyproject.toml` pytest configuration (the only `pyproject.toml` change), by
  `scripts/module.sh` on every pytest invocation including the `all` branch that `just test-affected` uses, and by
  `scripts/dist_only.sh`; both scripts prepend `packages/devkit-dist/tests/support` to `PYTHONPATH` when they pass it,
  so packages whose pytest `pythonpath` lacks that directory can import it, and a duplicate `-p` is skipped by pytest.
  Run paths that load neither (the CI compact run at `.github/workflows/ci.yml:54` and `devkit rules test`) run on
  a CI home with no global receipt or run no workspace sync; they are not covered. Subprocess tests that run the CLI
  pass an isolated home explicitly. `tests/e2e/smoke.sh` gains a global section whose `devkit` invocations run with an
  isolated `HOME` and the pinned `UV_CACHE_DIR`, covering sync, prune, recovery, eligibility refusal, the contract
  citation and the overlap notice.
- **D10 Version skew** (decided by the user, `q7`): a global sync that would replace a bundle whose receipt
  `bundle_version` is higher than the running environment's adds the NOTICE `GLOBAL_BUNDLE_DOWNGRADE` naming each
  bundle with both versions and the environment running `devkit`; it names no command (the remedy, running from the
  environment with the newer bundle, is outside devkit), and the sync still proceeds.
- **D11 Ordering**: this proposal lands independently and is verified with fixture bundles; no bundle shipped today
  sets `global_eligible`. `PROP-essential-package` is the expected first eligible bundle set, and
  `PROP-dispatch-package` depends on both. Development's manual host check uses the first eligible real bundle on the
  base when one exists, otherwise a fixture bundle, and says which.

### Open items carried to Development

- Live discovery of `~/.agents/skills` by Codex and of `~/.gemini/config/agents/` by Antigravity is documented but not
  run on a host; the final change report records a manual host check (D11).
