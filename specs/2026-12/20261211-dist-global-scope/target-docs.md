---
id: PROP-dist-global-scope-target
title: Target Living Spec Structure for PROP-dist-global-scope
status: draft
proposal: SPEC-dist-global-scope
created_at: 2026-12-11
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/capabilities/distribution/CAP-DIST-global-scope.md
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
  - file: docs/capabilities/distribution/CAP-DIST-manifest-spec.md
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

Items cite the decisions D1-D11 of `proposal.md` section 3 and `ADR-dist-global-scope-root`. Line numbers are at
HEAD `995a37a81`. CAP-DIST-global-scope (planned) is written as plain text until the document exists; Development
writes it as a backticked ID.

---

## 1. System Capabilities Plan (docs/capabilities/)

Drafts that name a question (`q1`-`q7` of historical Git `038e9dbef5a257f27343b9a7bac3920173954915:docs/proposals/PROP-dist-global-scope/envelopes/worker-01.yaml`) state the user's answer recorded in
historical Git `038e9dbef5a257f27343b9a7bac3920173954915:docs/proposals/PROP-dist-global-scope/envelopes/answer-01.yaml`.

### CAP-DIST-global-scope (new document)

New capability `docs/capabilities/distribution/CAP-DIST-global-scope.md`, title "User-Global Installation Scope",
`area: distribution`, `status: active` when it lands, entrypoints under
`packages/devkit-dist/src/devkit_dist/features/distribution/` (the global layout model, the global destination map,
the eligibility check and the overlap and downgrade notices). In scope: the `--global` interface, the global state
directory and layout, global destinations, global selection and eligibility, the overlap and downgrade notices. Out
of scope, by owner: workspace layout and ownership (`CAP-DIST-workspace-ownership`), transaction mechanics
(`CAP-DIST-sync-and-transactions`), projection contents (`CAP-DIST-agent-projections`), asset kinds and manifest keys
(`CAP-DIST-manifest-spec`), host settings (never written).

#### Interface

| Item | Contract |
| --- | --- |
| Commands | `devkit sync --global [--check \| --recover \| --dry-run] [--agent <name>]... [--no-agents] [--preset <bundle[:preset]>]... [--no-save]`; `devkit add --global [--dry-run] <bundle[:preset]>...`; `devkit remove --global [--dry-run] <bundle>...`; `devkit status --global [--bundles]` |
| Refused combinations | `--global` with `--workspace-root`; `sync --global --locked` (both `ARGUMENT_INVALID`) |
| State | `~/.config/devkit/`: `config.toml`, `installation.json`, `managed/<bundle>/`, `transient/` |
| Destinations | `~/.claude/skills/<id>/`, `~/.claude/agents/<id>.md`, `~/.agents/skills/<id>/`, `~/.codex/agents/<id>.toml`, `~/.gemini/config/skills/<id>/`, `~/.gemini/config/agents/<id>.md` |
| Errors | `ARGUMENT_INVALID`, `GLOBAL_ASSET_INELIGIBLE`, `CONFIG_INVALID`, and the workspace codes `SYNC_CONFLICT`, `WORKSPACE_UNSAFE`, `SELECTION_INVALID`, `TRANSACTION_PENDING`, `RECOVERY_BLOCKED` |
| Notices | `GLOBAL_SKILL_OVERLAP` (NOTICE, workspace `sync` and `status`), `GLOBAL_BUNDLE_DOWNGRADE` (NOTICE, global `sync`), and the workspace notices that apply (`ORPHAN_LEFT`, `ASSET_UNPROJECTED`) |
| `status --global` result | The workspace `devkit status` object without `guidance_block`, `seeded`, `override_drift`, `host_hooks` and `opted_out`; `receipt`, `schema`, `selection`, `files`, `pending_journal`, `tool`, `errors` and `notices` are kept |

#### Rule drafts

1. **Global flag**: WHERE `--global` is given to `devkit sync`, `devkit add`, `devkit remove` or `devkit status`,
   devkit-dist MUST read and write the user-global installation instead of a workspace.
2. **Global flag exclusivity**: IF `--global` is combined with `--workspace-root`, or `devkit sync --global` with
   `--locked`, THEN devkit-dist MUST exit with `ARGUMENT_INVALID` naming both flags and write nothing.
3. **Global state directory**: devkit-dist MUST keep the global `config.toml`, `installation.json`, `managed/` and
   `transient/` in `.config/devkit/` under the home directory, whatever `XDG_CONFIG_HOME` holds.
4. **Global transaction root**: WHILE operating at global scope, devkit-dist MUST use the home directory as the
   installation root, so receipt, journal and deployed-record paths are canonical paths relative to it.
5. **Global write boundary**: WHILE operating at global scope, devkit-dist MUST write only in the global state
   directory, in the asset entries of the destination table and in the per-host asset directories it creates for an
   agent in `agents` that receives an asset.
6. **No workspace steps at global scope**: WHILE operating at global scope, devkit-dist MUST NOT run the devkit-root,
   Git, Git policy, ignore or projection Git checks, or any post-sync or preview extension.
7. **Explicit global selection**: WHILE operating at global scope, devkit-dist MUST select only the bundles the global
   `config.toml` names and MUST ignore `auto_select`.
8. **No constitution at global scope**: WHILE operating at global scope, devkit-dist MUST deploy no bundle
   constitution and no guidance block.
9. **Global eligibility**: IF a global selection would deploy an asset other than an eligible skill, an eligible
   subagent or an unseeded document, THEN devkit-dist MUST refuse the selection before any write with
   `GLOBAL_ASSET_INELIGIBLE`, naming each `<bundle>:<asset>` with its reason, and leave the global `config.toml`
   unchanged. A skill or subagent is eligible when its manifest entry sets `global_eligible = true`, and a skill also
   when it receives no generated context prerequisite (questions `q1` and `q6`).
10. **Global configuration tables**: IF the global `config.toml` holds a table other than `[presets]`, `agents`,
    bundle variables, `[subagents]` or `[presentation]`, THEN devkit-dist MUST refuse it with `CONFIG_INVALID`.
11. **Global ownership**: WHILE operating at global scope, devkit-dist MUST apply
    `CAP-DIST-workspace-ownership#foreign-files` and `CAP-DIST-workspace-ownership#user-modifications` to the global
    destinations and the global receipt.
12. **Global transactions**: WHILE operating at global scope, devkit-dist MUST lock, journal, replace, prune and
    recover as `CAP-DIST-sync-and-transactions#project-lock`, `CAP-DIST-sync-and-transactions#write-ahead-journal`,
    `CAP-DIST-sync-and-transactions#atomic-replacement`, `CAP-DIST-sync-and-transactions#directory-pruning` and
    `CAP-DIST-sync-and-transactions#recovery` state, with the lock and journal under the global `transient/`.
13. **Global symlink boundary**: IF any component of a managed path below the home directory is a symbolic link,
    THEN global sync MUST stop with `WORKSPACE_UNSAFE` before any write, naming every such path (question `q4`).
14. **Global contract citation**: WHEN a subagent is projected at global scope, its `Role contract:` line MUST cite
    the absolute path of its managed contract in the global state directory.
15. **Global advisory commands**: WHEN devkit-dist names a devkit command in an advisory raised at global scope, the
    command MUST carry `--global` and use the bare `devkit` form.
16. **Global skill overlap notice**: WHEN workspace `devkit sync` or `devkit status` runs and the global receipt
    exists and parses, devkit-dist MUST add one `GLOBAL_SKILL_OVERLAP` NOTICE naming each skill ID that the two
    receipts record in directories one host reads: `.claude/skills/<id>` with `~/.claude/skills/<id>`, and
    `.agents/skills/<id>` with `~/.agents/skills/<id>` or `~/.gemini/config/skills/<id>` (question `q5`).
17. **Overlap read failure**: IF the global receipt is absent, cannot be parsed or is unsafe to read (`RECEIPT_INVALID`
    or `WORKSPACE_UNSAFE`), THEN workspace `devkit sync` and `devkit status` MUST report nothing about it and keep
    their result; the overlap read checks no global file on disk.
18. **Global bundle downgrade notice**: WHEN a global sync replaces the files of a bundle whose global receipt records
    a higher `bundle_version` than the running environment provides, devkit-dist MUST add one
    `GLOBAL_BUNDLE_DOWNGRADE` NOTICE naming each bundle with both versions and the environment running `devkit`, and
    naming no command (question `q7`).
19. **Global status**: WHEN `devkit status --global` runs, devkit-dist MUST report the global installation with the
    fields the Interface table keeps and read no workspace.
20. **Global edited-file fix**: IF a global sync stops with `SYNC_CONFLICT` for an edited file, THEN its fix MUST
    offer only restoring or deleting the edited file and syncing again, and name no `devkit override` command.

### CAP-DIST-manifest-spec

#### Rule drafts

1. **Global eligibility key**: An asset entry of kind `skill` or `subagent` MAY set
   `global_eligible = true` to declare that its body works outside a devkit workspace; the key defaults to `false`,
   and IF another kind sets it, THEN `devkit bundle validate` and discovery MUST report `BUNDLE_INVALID`
   (question `q1`). Development writes it as two rules if the response split requires it.

### CAP-DIST-agent-projections

#### Edited in place (ID kept)

- Lead paragraph (lines 21-24): append "User-global destinations and what may be installed there are owned by
  CAP-DIST-global-scope (planned)."
- **Host configuration boundary** bullet (lines 76-80): "Outside `.devkit/` and the agent directories it writes only
  the guidance block of the root `AGENTS.md` and seeded files" gains ", and at global scope only the global state
  directory and the user asset directories of CAP-DIST-global-scope (planned)". The rest of the bullet, including
  "never touches other host settings, credentials, trust configuration or user-level instruction files", is
  unchanged.

### CAP-DIST-sync-and-transactions

#### Edited in place (ID kept)

- **Receipt path base** (section 1, lines 110-114): "The receipt holds no absolute paths" becomes "The receipt holds
  no absolute paths: its paths are relative to the installation root, the workspace root or, at global scope, the
  home directory (CAP-DIST-global-scope (planned))." The owned-destination sentence names `.config/devkit/managed/` and the
  global destinations as the owned prefixes at global scope. Escaping and non-canonical paths stay
  `RECEIPT_INVALID`.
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
  (`docs/materials/2026-12/20261211-dist-global-scope/20261211-dist-global-scope-scout-projection.md`).

### Decisions

- `ADR-dist-global-scope-root` is promoted to an ADR at handoff. It supersedes no ADR; it applies
  `ADR-prune-dist-cli-surface` (one route per question) without changing it.

---

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

- `docs/development/reference/distribution.md`: `--global` under Sync Options and on `add`, `remove` and `status`;
  the global state directory and `config.toml` tables; the `global_eligible` manifest key; `GLOBAL_ASSET_INELIGIBLE`
  in Error codes and `GLOBAL_SKILL_OVERLAP` and `GLOBAL_BUNDLE_DOWNGRADE` in the notice table; fixes for global errors use the bare `devkit ... --global` form, never `uv run`.
- `docs/steering/glossary.md`: add **User-global scope**: the installation devkit-dist manages under `~/.config/devkit/`
  and the hosts' user asset directories with `--global`; excludes a workspace and host settings; owner
  CAP-DIST-global-scope (planned); code identifier `--global`.
- `guides/INSTALL_GUIDE.md` and `packages/devkit-dist/README.md`: one short section each on installing personal
  standalone assets with `devkit add --global` and `devkit sync --global`.
- A pytest plugin in `packages/devkit-dist/tests/support/`, loaded with `-p` by the root `pyproject.toml` pytest
  configuration and by every pytest invocation of `scripts/module.sh` and `scripts/dist_only.sh` (which prepend its
  directory to `PYTHONPATH`): isolates the global home directory in those runs (D9); not a Living Spec file.
- No rule, workflow or skill changes; no `.devkit/architecture.toml` feature edge (the work stays in the
  `distribution` feature).

---

## 5. System Before & After Comparison (Before & After)

| Aspect | Before | After |
| --- | --- | --- |
| Personal skills in every repository | External script symlinks into three home directories, no receipt | `devkit sync --global` copies eligible assets with a receipt, pruning and recovery |
| Codex user skills | Linked into `~/.codex/skills` (undocumented) | `~/.agents/skills` (documented) |
| Antigravity user subagents | Not installed | `~/.gemini/config/agents/` |
| Subagent contract citation outside devkit repositories | Dangling `.devkit/managed/...` | Absolute path under `~/.config/devkit/managed/` |
| Same skill in both scopes | Silent; Claude Code personal skill shadows the project skill | `GLOBAL_SKILL_OVERLAP` notice in workspace sync and status |
| Global eligibility | None (any linked skill) | Explicit `global_eligible = true` per asset, refusal otherwise |
| Workspace sync, `just test-dist` | Unchanged | Unchanged except the overlap notice |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | `DOMAIN-bundle-selection-and-installation`: add one relationship row "Installation scope": a workspace installation and the user-global installation have separate selections, receipts and destinations; one conceptual asset can be deployed in both, which the skill overlap notice reports; global eligibility is an authored manifest fact | Owner of the rule: CAP-DIST-global-scope (planned); the domain row cites it | Update the table; `devkit rules check` on the file |
| Design | Unaffected: `DESIGN-distribution-file-directory-replacement` describes the replacement mechanism, which global scope calls unchanged at another root (`ADR-dist-global-scope-root`, D2) | `CAP-DIST-sync-and-transactions` | Reconcile confirms no mechanism text changed |
| Operations | `OPS-distribution-sync`: add one routing row "`WORKSPACE_UNSAFE` or `SYNC_CONFLICT` at a global destination": evidence is a link or unowned entry under a host's user asset directory, often a legacy setup-script link; owner CAP-DIST-global-scope (planned) (the actual advisory lists the paths; devkit never removes them). Existing rows apply to global recovery unchanged | CAP-DIST-global-scope (planned) | Update the table; `devkit rules check` on the file |

Boundaries: `proposal.md` `owns` lists every target directory; `docs/domain/distribution/DOMAIN-bundle-selection-and-installation.md`
and `docs/operations/OPS-distribution-sync.md` are added as exact files.
