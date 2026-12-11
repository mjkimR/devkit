---
id: PADR-dist-global-scope-root
title: Isolated user-global distribution root
summary: For standalone skills and subagents needed in every repository, we add --global to devkit sync, add, remove and status with one isolated root under XDG_CONFIG_HOME/devkit, to reuse receipt and transaction safety, accepting a second root whose paths external callers rely on.
proposal: PROP-dist-global-scope
status: draft
created_at: 2026-12-11
---

# [PADR-dist-global-scope-root] Isolated user-global distribution root

## 1. Context & Problem Statement

`devkit-dist` installs bundles only into a project root: the receipt, lock, journal, managed copies and native
projections all hang off `.devkit/` and repository-relative agent directories
(`CAP-DIST-sync-and-transactions`, `CAP-DIST-workspace-ownership`, `CAP-DIST-agent-projections`). Personal standalone
skills and subagents that should reach every repository on a machine are linked into the hosts' home directories by
an external shell script with no receipt, so retired or renamed skills leave dangling links and nothing records
ownership. A user-global install needs a second root whose layout, CLI grammar and home destinations external
callers (the setup scripts, `PROP-essential-package`, `PROP-dispatch-package`) will invoke and rely on.

## 2. Decision Drivers

- Reuse of the transaction and ownership guarantees without restating them (`ARCH-05-4-distribution-components`
  principles 4 and 5).
- One route per question on the CLI (`ADR-prune-dist-cli-surface`).
- Isolation: the workspace contract and `just test-dist` stay unchanged, and a home directory is never mistaken for
  a workspace.
- Reversibility: the root path and the flag become a contract with callers outside this repository.

## 3. Considered Options

- **Keep the external symlink script** (current state): no work here, but no receipt, no pruning and no ownership.
- **`--global` flag on `sync`, `add`, `remove` and `status`, one root at `$XDG_CONFIG_HOME/devkit/` mirroring the
  `.devkit/` layout** (selected): one verb set; the transaction services take a layout parameter.
- **A `devkit global ...` command group**: a second statement of the same four verbs and their options, against one
  route per question.
- **Root at `~/.devkit/`**: shorter, but the same directory name that project discovery deliberately refuses to
  claim at the home directory (`packages/devkit-dist/src/devkit_dist/features/project/repositories/project.py:111-114`).
- **Split XDG roots** (config under `$XDG_CONFIG_HOME`, receipt, lock and journal under `$XDG_STATE_HOME`): closer to
  the XDG convention, but two roots for one transaction and a layout the workspace code does not share.
- **A content-addressed store with symlinked host entries**: atomic generations and rollback, but host entries become
  links, against verbatim copies (`ARCH-05-4-distribution-components` principle 1) and the destination symlink
  refusal.

## 4. Decision Outcome

Chosen: the `--global` flag with one isolated root, because it reuses the receipt, lock, journal and ownership code
paths unchanged in meaning and keeps one route per command.

- `devkit sync`, `devkit add`, `devkit remove` and `devkit status` take `--global`, which selects the user-global
  installation instead of a workspace and cannot be combined with `--workspace-root`. → CAP-DIST-global-scope (planned)
- The global root is `$XDG_CONFIG_HOME/devkit/`, or `~/.config/devkit/` when the variable is unset or not absolute,
  and holds `config.toml`, `installation.json`, `managed/` and `transient/` in the `.devkit/` layout. → CAP-DIST-global-scope (planned)
- Global scope writes only its root and the per-host user asset directories, and never treats the home directory as
  a workspace. → CAP-DIST-global-scope (planned)
- Global scope selects only bundles its `config.toml` names, ignoring `auto_select`, and admits only standalone
  skills, standalone subagents and unseeded documents. → CAP-DIST-global-scope (planned)
- Global installs keep the workspace receipt-signature ownership, pre-flight conflict checks, lock, write-ahead
  journal, atomic replacement, pruning and recovery. → `ARCH-05-4-distribution-components` the **Global scope reuse**
  draft (MUST)

## 5. Consequences

- Positive: personal assets get receipts, pruning and recovery; the setup scripts can delegate home installation to
  `devkit sync --global`.
- Negative: the root path, the flag and the home destinations become an external contract; moving them later needs
  a migration of existing global receipts.
- Risk: a global sync run from a project virtual environment sees that environment's bundles; a selected bundle it
  lacks is refused (`SELECTION_INVALID`), never pruned.
- Follow-up: when a host documents a new user-level directory, the per-host destination map changes in one place.

## 6. Confirmation

Integration tests of global sync under an isolated `HOME` and `XDG_CONFIG_HOME` in `packages/devkit-dist/tests/`,
the global section of `tests/e2e/smoke.sh`, and `just test-dist` without `devkit-agt`.
