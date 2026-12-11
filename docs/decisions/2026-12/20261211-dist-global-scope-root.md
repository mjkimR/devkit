---
id: ADR-dist-global-scope-root
title: Isolated user-global distribution root
summary: For standalone skills and subagents needed in every repository, we add --global to devkit sync, add, remove and status with one home-rooted installation at ~/.config/devkit, to reuse receipt and transaction safety, accepting a second root whose paths callers rely on.
proposal: SPEC-dist-global-scope
status: accepted
created_at: 2026-12-11
---

# [ADR-dist-global-scope-root] Isolated user-global distribution root

## 1. Context & Problem Statement

`devkit-dist` installs bundles only into a project root: the receipt, lock, journal, managed copies and native
projections all hang off `.devkit/` and repository-relative agent directories
(`CAP-DIST-sync-and-transactions`, `CAP-DIST-workspace-ownership`, `CAP-DIST-agent-projections`). Personal standalone
skills and subagents that should reach every repository on a machine are linked into the hosts' home directories by
an external shell script with no receipt, so retired or renamed skills leave dangling links and nothing records
ownership. A user-global install needs a second root whose layout, CLI grammar and home destinations external
callers (the setup scripts, `SPEC-essential-package`, `SPEC-dispatch-package`) will invoke and rely on.

## 2. Decision Drivers

- Reuse of the transaction and ownership guarantees without restating them (`ARCH-05-4-distribution-components`
  principles 4 and 5).
- One route per question on the CLI (`ADR-prune-dist-cli-surface`).
- Isolation: the workspace contract and `just test-dist` stay unchanged, and a home directory is never mistaken for
  a workspace.
- Reversibility: the root path and the flag become a contract with callers outside this repository.

## 3. Considered Options

- **Keep the external symlink script** (current state): no work here, but no receipt, no pruning and no ownership.
- **`--global` flag on `sync`, `add`, `remove` and `status`, state at `~/.config/devkit/` in the `.devkit/` layout,
  transaction root at the home directory** (selected): one verb set; the transaction services take a layout
  parameter; every receipt and journal path stays canonical and relative to one root.
- **State root honoring `$XDG_CONFIG_HOME`**: the XDG convention, but a state directory outside the home directory
  cannot be relative to the transaction root, and two values of the variable give two installations managing the
  same home destinations with separate locks.
- **A `devkit global ...` command group**: a second statement of the same four verbs and their options, against one
  route per question.
- **Root at `~/.devkit/`**: shorter, but the same directory name that project discovery deliberately refuses to
  claim at the home directory (`packages/devkit-dist/src/devkit_dist/features/project/repositories/project.py:111-114`).
- **Split XDG roots** (config under `$XDG_CONFIG_HOME`, receipt, lock and journal under `$XDG_STATE_HOME`): closer to
  the XDG convention, but three bases for one transaction and a layout the workspace code does not share.
- **A content-addressed store with symlinked host entries**: atomic generations and rollback, but host entries become
  links, against verbatim copies (`ARCH-05-4-distribution-components` principle 1) and the destination symlink
  refusal.

## 4. Decision Outcome

Chosen: the `--global` flag with a home-rooted installation, because it reuses the receipt, lock, journal and
ownership code paths with one more layout, keeps one installation per home directory and keeps one route per command.

- `devkit sync`, `devkit add`, `devkit remove` and `devkit status` take `--global`, which selects the user-global
  installation instead of a workspace and cannot be combined with `--workspace-root`. → `CAP-DIST-global-scope#global-flag`,
  `CAP-DIST-global-scope#global-flag-exclusivity` (MUST)
- The global state is `~/.config/devkit/` under the home directory, holding `config.toml`, `installation.json`,
  `managed/` and `transient/` in the `.devkit/` layout; `XDG_CONFIG_HOME` is not read. →
  `CAP-DIST-global-scope#global-state-directory` (MUST)
- At global scope the transaction root is the home directory, and receipt and journal paths are relative to it. →
  `CAP-DIST-global-scope#global-transaction-root` and `CAP-DIST-sync-and-transactions` section 1 (receipt paths) (MUST)
- Global scope writes only its state directory and the per-host user asset directories, runs no workspace check or
  post-sync extension, and never treats the home directory as a workspace. →
  `CAP-DIST-global-scope#global-write-boundary`, `CAP-DIST-global-scope#no-workspace-steps-at-global-scope` (MUST)
- Global scope selects only bundles its `config.toml` names, ignoring `auto_select`, and admits only eligible skills,
  eligible subagents and unseeded documents. → `CAP-DIST-global-scope#explicit-global-selection`,
  `CAP-DIST-global-scope#global-eligibility` (MUST)
- Global installs keep the workspace receipt-signature ownership, pre-flight conflict checks, lock, write-ahead
  journal, atomic replacement, pruning and recovery. → `ARCH-05-4-distribution-components` principle 6
  (**Global scope reuse**) (MUST)

## 5. Consequences

- Positive: personal assets get receipts, pruning and recovery; the setup scripts can delegate home installation to
  `devkit sync --global`.
- Negative: the root path, the flag and the home destinations become a contract for callers such as the setup
  scripts; moving them later needs a migration of existing global receipts.
- Negative: users who set `XDG_CONFIG_HOME` still find the global state at `~/.config/devkit/`.
- Risk: a workspace rooted at the home directory shares the host destinations; ownership checks turn a collision
  into `SYNC_CONFLICT`, and the case is accepted rather than refused, so the workspace contract stays unchanged.
- Risk: a global sync run from a project virtual environment sees that environment's bundles; a selected bundle it
  lacks is refused (`SELECTION_INVALID`), never pruned.
- Follow-up: when a host documents a new user-level directory, the per-host destination map changes in one place.

## 6. Confirmation

Integration tests of global sync under an isolated home directory in `packages/devkit-dist/tests/`,
the global section of `tests/e2e/smoke.sh`, and `just test-dist` without `devkit-agt`.
