---
id: PROP-dist-global-scope-target
title: Target Living Spec Structure for PROP-dist-global-scope
status: draft
proposal: PROP-dist-global-scope
created_at: 2026-12-11
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/capabilities/distribution/CAP-DIST-global-scope.md
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
  - file: docs/architecture/ARCH-05-4-distribution-components.md
  - file: docs/domain/distribution/DOMAIN-bundle-selection-and-installation.md
  - file: docs/operations/OPS-distribution-sync.md
  - file: docs/development/reference/distribution.md
  - file: docs/steering/glossary.md
  - file: guides/INSTALL_GUIDE.md
  - file: packages/devkit-dist/README.md
---

# [Blueprint] PROP-dist-global-scope: Target Living Spec Structure for User-Global Asset Synchronization Scope

This document defines the target blueprint of the Living Spec changes proposal PROP-dist-global-scope makes if it is accepted, its capability rule drafts included. It represents a hypothesis plan subject to adjustment during implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md targets.

Items cite the decisions D1-D9 of `proposal.md` section 3 and `PADR-dist-global-scope-root`. Line numbers are at
HEAD `995a37a81`. CAP-DIST-global-scope (planned) is written as plain text until the document exists; Development
writes it as a backticked ID.

---

## 1. System Capabilities Plan (docs/capabilities/)

### CAP-DIST-global-scope (new document)

New capability `docs/capabilities/distribution/CAP-DIST-global-scope.md`, title "User-Global Installation Scope",
`area: distribution`, `status: active` when it lands, entrypoints under
`packages/devkit-dist/src/devkit_dist/features/distribution/` (the global layout model, the global destination map,
the eligibility check and the overlap notice). In scope: the `--global` interface, the global root and layout, global
destinations, global selection and eligibility, the overlap notice. Out of scope, by owner: workspace layout and
ownership (`CAP-DIST-workspace-ownership`), transaction mechanics (`CAP-DIST-sync-and-transactions`), projection
contents (`CAP-DIST-agent-projections`), asset kinds and `context_prerequisite` (`CAP-DIST-manifest-spec`), host
settings (never written).

#### Interface

| Item | Contract |
| --- | --- |
| Commands | `devkit sync --global [--check \| --recover] [--agent <name>]... [--no-agents]`, `devkit add --global <bundle[:preset]>...`, `devkit remove --global <bundle>...`, `devkit status --global [--bundles]` |
| Root | `$XDG_CONFIG_HOME/devkit/`, or `~/.config/devkit/` when unset or not absolute: `config.toml`, `installation.json`, `managed/<bundle>/`, `transient/` |
| Destinations | the table of D3: `~/.claude/skills/<id>/`, `~/.claude/agents/<id>.md`, `~/.agents/skills/<id>/`, `~/.codex/agents/<id>.toml`, `~/.gemini/config/skills/<id>/`, `~/.gemini/config/agents/<id>.md` |
| Errors | `ARGUMENT_INVALID` (`--global` with `--workspace-root`), `GLOBAL_ASSET_INELIGIBLE`, `CONFIG_INVALID`, and the workspace codes `SYNC_CONFLICT`, `WORKSPACE_UNSAFE`, `SELECTION_INVALID`, `TRANSACTION_PENDING`, `RECOVERY_BLOCKED` |
| Notices | `GLOBAL_ASSET_OVERLAP` (NOTICE, workspace `sync` and `status`), and the workspace notices that apply (`ORPHAN_LEFT`, `ASSET_UNPROJECTED`) |

#### Rule drafts

1. **Global flag**: WHERE `--global` is given to `devkit sync`, `devkit add`, `devkit remove` or `devkit status`,
   devkit-dist MUST read and write the user-global installation instead of a workspace.
2. **Global flag exclusivity**: IF `--global` is combined with `--workspace-root`, THEN devkit-dist MUST exit with
   `ARGUMENT_INVALID` targeting `--global` and write nothing.
3. **Global root**: devkit-dist MUST keep the global `config.toml`, `installation.json`, `managed/` and `transient/`
   under `$XDG_CONFIG_HOME/devkit/`, or under `~/.config/devkit/` when `XDG_CONFIG_HOME` is unset or not an absolute
   path.
4. **Global write boundary**: WHILE operating at global scope, devkit-dist MUST write only under the global root and
   at the asset entries of the global destination table.
5. **No workspace checks at global scope**: WHILE operating at global scope, devkit-dist MUST NOT apply the devkit-root,
   Git, Git policy, ignore or projection Git checks of a workspace.
6. **Explicit global selection**: WHILE operating at global scope, devkit-dist MUST select only the bundles the global
   `config.toml` names and MUST ignore `auto_select`.
7. **Global eligibility**: IF a global selection deploys an asset other than a skill that receives no generated
   context prerequisite, an eligible subagent or an unseeded document, THEN devkit-dist MUST refuse it before any
   write with `GLOBAL_ASSET_INELIGIBLE`, naming each `<bundle>:<asset>` with its reason, and leave the global
   `config.toml` unchanged. The subagent criterion is settled by question `q1`.
8. **Global configuration tables**: IF the global `config.toml` holds a table other than `[presets]`, `agents`, bundle
   variables or `[subagents]`, THEN devkit-dist MUST refuse it with `CONFIG_INVALID`.
9. **Global ownership**: WHILE operating at global scope, devkit-dist MUST apply `CAP-DIST-workspace-ownership#foreign-files`
   and `CAP-DIST-workspace-ownership#user-modifications` to the global destinations and the global receipt.
10. **Global transactions**: WHILE operating at global scope, devkit-dist MUST lock, journal, replace, prune and
    recover as `CAP-DIST-sync-and-transactions#project-lock`, `CAP-DIST-sync-and-transactions#write-ahead-journal`,
    `CAP-DIST-sync-and-transactions#atomic-replacement`, `CAP-DIST-sync-and-transactions#directory-pruning` and
    `CAP-DIST-sync-and-transactions#recovery` state, with the lock and journal under the global `transient/`.
11. **Global symlink boundary**: IF a global asset entry or any path below it is a symbolic link, THEN global sync
    MUST stop with `WORKSPACE_UNSAFE` before any write, naming every such path; directories above the per-host asset
    directory are resolved as the file system gives them (question `q4`).
12. **Global contract citation**: WHEN a subagent is projected at global scope, its `Role contract:` line MUST cite
    the absolute path of its managed contract under the global root.
13. **Global overlap notice**: WHEN workspace `devkit sync` or `devkit status` runs and the global receipt exists and
    parses, devkit-dist MUST add one `GLOBAL_ASSET_OVERLAP` NOTICE naming each `<kind> <asset-id> (<agent>)` that
    both receipts deploy for the same agent.
14. **Overlap read failure**: IF the global receipt is absent or cannot be parsed, THEN workspace `devkit sync` and
    `devkit status` MUST report nothing about it and keep their result.
15. **Global status**: WHEN `devkit status --global` runs, devkit-dist MUST report the global installation in the
    `devkit status` result shape and read no workspace.

### CAP-DIST-agent-projections

#### Edited in place (ID kept)

- Lead paragraph (lines 21-24): append "User-global destinations and what may be installed there are owned by
  CAP-DIST-global-scope (planned)."
- **Host configuration boundary** bullet (lines 76-80): "Outside `.devkit/` and the agent directories it writes only
  the guidance block of the root `AGENTS.md` and seeded files" gains ", and at global scope only the global root and
  the user asset directories of CAP-DIST-global-scope (planned)". The rest of the bullet, including "never touches other host
  settings, credentials, trust configuration or user-level instruction files", is unchanged.

### CAP-DIST-sync-and-transactions

#### Edited in place (ID kept)

- Section 3 lead (before rule 1 at line 392): add "The user-global installation applies these guarantees at its own
  root (CAP-DIST-global-scope (planned))."

### CAP-DIST-workspace-ownership

#### Edited in place (ID kept)

- Section 2 lead (lines 43-49): add "The user-global installation applies the foreign-file and user-modification
  rules to its own destinations (CAP-DIST-global-scope (planned))."

---

## 2. Use Cases Plan (docs/usecases/)

Unaffected: no use case owns a personal machine setup journey; `UC-adopt-in-an-existing-repository` covers repository
adoption, which global scope leaves unchanged (`rg -l "devkit sync" docs/usecases` lists only repository and delivery
journeys). No screens change.

---

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

### ARCH-05-4-distribution-components

- **Global scope reuse** draft, appended as principle 6 after line 30: "**Global scope reuse**: the user-global
  installation MUST reuse principles 3-5 at its own root; it adds a layout and a destination map, never a second
  transaction or ownership mechanism."
- Principle 2 (lines 20-22) gains one sentence: "At global scope the bundles are those installed in the environment
  running `devkit`, normally a `uv tool` install, with no project lock."
- `docs/architecture/` search for `HOME`, `global`, `user-level`, `~/`, `NATIVE_DIRS` and `projection` found no other
  normative line the change contradicts: `ARCH-08-2-resource-taxonomy` line 79 (`get-context` unless
  `context_prerequisite = false`) holds, since an eligible global skill receives no prerequisite;
  `ARCH-04-1-ecosystem-boundaries` lines 109-111 (host support status) are unchanged
  (`materials/20261211-dist-global-scope-scout-projection.md`).

### Decisions

- `PADR-dist-global-scope-root` is promoted to an ADR at handoff. It supersedes no ADR; it applies
  `ADR-prune-dist-cli-surface` (one route per question) without changing it.

---

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

- `docs/development/reference/distribution.md`: `--global` under Sync Options and on `add`, `remove` and `status`;
  the global root and `config.toml` tables; `GLOBAL_ASSET_INELIGIBLE` in Error codes and `GLOBAL_ASSET_OVERLAP` in
  the notice table; fixes for global errors use the bare `devkit ... --global` form, never `uv run`.
- `docs/steering/glossary.md`: add **User-global scope**: the installation devkit-dist manages under the global root
  and the hosts' user asset directories with `--global`; excludes a workspace and host settings; owner
  CAP-DIST-global-scope (planned); code identifier `--global`.
- `guides/INSTALL_GUIDE.md` and `packages/devkit-dist/README.md`: one short section each on installing personal
  standalone assets with `devkit add --global` and `devkit sync --global`.
- No rule, workflow or skill changes; no `.devkit/architecture.toml` feature edge (the work stays in the
  `distribution` feature).

---

## 5. System Before & After Comparison (Before & After)

| Aspect | Before | After |
| --- | --- | --- |
| Personal skills in every repository | External script symlinks into three home directories, no receipt | `devkit sync --global` copies eligible assets with a receipt, pruning and recovery |
| Codex user skills | Linked into `~/.codex/skills` (undocumented) | `~/.agents/skills` (documented) |
| Antigravity user subagents | Not installed | `~/.gemini/config/agents/` |
| Subagent contract citation outside devkit repositories | Dangling `.devkit/managed/...` | Absolute path under the global root |
| Same asset in both scopes | Silent; Claude Code personal skill shadows the project skill | `GLOBAL_ASSET_OVERLAP` notice in workspace sync and status |
| Workspace sync, `just test-dist` | Unchanged | Unchanged except the overlap notice |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | `DOMAIN-bundle-selection-and-installation`: add one relationship row "Installation scope": a workspace installation and the user-global installation have separate selections, receipts and destinations; one conceptual asset can be deployed in both, which the overlap notice reports | Owner of the rule: CAP-DIST-global-scope (planned); the domain row cites it | Update the table; `devkit rules check` on the file |
| Design | Unaffected: `DESIGN-distribution-file-directory-replacement` describes the replacement mechanism, which global scope calls unchanged at another root (`PADR-dist-global-scope-root`, D2) | `CAP-DIST-sync-and-transactions` | Reconcile confirms no mechanism text changed |
| Operations | `OPS-distribution-sync`: add one routing row "`WORKSPACE_UNSAFE` or `SYNC_CONFLICT` at a global destination": evidence is a link or unowned entry under a host's user asset directory, often a legacy setup-script link; owner CAP-DIST-global-scope (planned) (the actual advisory lists the paths; devkit never removes them). Existing rows apply to global recovery unchanged | CAP-DIST-global-scope (planned) | Update the table; `devkit rules check` on the file |

Boundaries: `proposal.md` `owns` lists every target directory; `docs/domain/distribution/DOMAIN-bundle-selection-and-installation.md`
and `docs/operations/OPS-distribution-sync.md` are added as exact files.
