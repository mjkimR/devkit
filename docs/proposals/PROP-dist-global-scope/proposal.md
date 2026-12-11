---
id: PROP-dist-global-scope
title: User-Global Asset Synchronization Scope in devkit-dist
summary: "Add an isolated, receipt-tracked user-global distribution scope to devkit-dist with per-host HOME projections, standalone asset-kind guards, global subagent contract headers, and overlap notices."
status: reviewing                       # draft | reviewing | accepted
created_at: 2026-12-11
target_area: capabilities/distribution/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
milestone: MS-agent-asset-consolidation
boundaries:
  owns:
    - docs/architecture/
    - docs/capabilities/distribution/
    - docs/development/reference/
    - docs/domain/distribution/DOMAIN-bundle-selection-and-installation.md
    - docs/operations/OPS-distribution-sync.md
    - docs/steering/glossary.md
    - guides/
    - packages/devkit-dist/
    - tests/e2e/
    - README.md
  excludes:
    - packages/devkit/
    - packages/devkit-docs/
    - packages/devkit-spec/
    - packages/devkit-adaptive/
    - packages/devkit-catalog/
    - packages/devkit-viewer/
    - models/devkit-embed/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-dist-global-scope] User-Global Asset Synchronization Scope in devkit-dist

## 1. Background & Hypothesis

Evidence is pinned at HEAD `995a37a81` of `plan-dist-global-scope`; scout returns are `envelopes/scout-01.yaml` to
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
     Codex user skills location (`materials/20261211-dist-global-scope-scout-hosts.md`).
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

## 2. Technical Spike Questions

- **Q1 (CLI grammar and global state root)**: answered by D1 and D2 and `PADR-dist-global-scope-root`.
- **Q2 (Per-host global projection paths)**: answered by D3 from official documentation; live discovery is not
  verified (open items).
- **Q3 (Eligibility guard and foreign-file ownership)**: answered by D4 and D5; the subagent criterion is question
  `q1`.
- **Q4 (Global `Role contract:` header and overlap notice)**: answered by D6 and D7.

## 3. Proposed Design & Impact

Extend `devkit-dist` (`ARCH-05-4-distribution-components`, `CAP-DIST-sync-and-transactions`,
`CAP-DIST-workspace-ownership`, `CAP-DIST-agent-projections`) with a user-global installation scope, owned by a new
capability CAP-DIST-global-scope (planned). Rule drafts are in `target-docs.md`.

### Planning decisions

- **D1 Grammar**: `devkit sync` (with `--check` and `--recover`), `devkit add`, `devkit remove` and `devkit status`
  take `--global`; it cannot be combined with `--workspace-root` (`ARGUMENT_INVALID`). `config`, `override`,
  `context`, `playbook` and `bundle` get no `--global`. Deciding drivers: one route per question
  (`ADR-prune-dist-cli-surface`) and the `--global` grammar `PROP-essential-package` already assumes. The grammar
  stays inside `packages/devkit-dist` (`packages/devkit-dist/src/devkit_dist/features/distribution/cli/app.py:12-22`);
  `packages/devkit/` is untouched.
- **D2 Isolated root**: `$XDG_CONFIG_HOME/devkit/` (`~/.config/devkit/` when unset or not absolute) holds
  `config.toml`, `installation.json`, `managed/` and `transient/` in the `.devkit/` layout. Global mode skips the
  devkit-root and Git checks, Git policy, ignore checks and projection Git diagnostics, which have no meaning there.
  Recorded in `PADR-dist-global-scope-root`. The transaction services take a layout value (root, state paths,
  destination map); the existing module constants keep their names because 40 `packages/devkit/` modules import
  these internals (scout-01 finding 4).
- **D3 Per-host destinations** (one static global map beside `NATIVE_DIRS`, all under `Path.home()`):

  | Agent | Skills | Subagents |
  | --- | --- | --- |
  | `claude-code` | `~/.claude/skills/<asset-id>/` | `~/.claude/agents/<asset-id>.md` |
  | `codex` | `~/.agents/skills/<asset-id>/` | `~/.codex/agents/<asset-id>.toml` |
  | `antigravity` | `~/.gemini/config/skills/<asset-id>/` | `~/.gemini/config/agents/<asset-id>.md` |

  Codex and Antigravity do not share a global skills directory, so each gets its own projection. File contents follow
  the workspace projection rules of `CAP-DIST-agent-projections` (variants, invocation settings, verbatim native
  files); `agents` in the global `config.toml` narrows the hosts as in a workspace.
- **D4 Selection and eligibility**: global scope selects only bundles its `config.toml` names and ignores
  `auto_select`, so the running environment never adds bundles by itself. It admits `skill` assets that receive no
  generated context prerequisite (the predicate of the Skill context prerequisite bullet of
  `CAP-DIST-agent-projections`: `context_prerequisite = false`, or a bundle with no context sources), standalone
  `subagent` assets (criterion: question `q1`) and unseeded `document` assets (managed copies only). A selection that
  deploys any other asset (`instruction`, `playbook`, `rule`, `workflow`, `gate`, `hook`, `guidance`, a seeded
  document, a prerequisite-bearing skill or an ineligible subagent) is refused before any write with
  `GLOBAL_ASSET_INELIGIBLE` naming each `<bundle>:<asset>` and its reason; `config.toml` is left unchanged. No
  bundle constitution or guidance block is installed globally.
- **D5 Ownership and legacy links**: global installs use the receipt-signature ownership, `SYNC_CONFLICT` for
  unowned or edited still-desired files, `ORPHAN_LEFT` for edited retired files and deletion only of unchanged owned
  files (`CAP-DIST-workspace-ownership#user-modifications`, `CAP-DIST-workspace-ownership#foreign-files`). A symlink
  at an asset entry or inside it is refused (`WORKSPACE_UNSAFE`) before any write; a legacy setup-scripts link at
  `~/.claude/skills/<id>` therefore stops the sync with every such path listed, and devkit never deletes it. The
  symlink check starts at the per-host asset directory: a symlinked ancestor such as `~/.claude` (a dotfiles
  checkout) is followed (question `q4`). Unrelated entries in the host directories are never read or written.
- **D6 Role contract citation**: global subagent projections cite the absolute path of their managed contract under
  the global root (`<global root>/managed/<bundle>/subagents/<role>.md`); the inlined body is unchanged. Bundle role
  files are kept under the global `managed/` so a caller can pass their absolute path.
- **D7 Overlap notice**: workspace `devkit sync` (including `--check`) and `devkit status` read the global receipt
  read-only when it exists and parses; for each skill or subagent asset ID deployed for the same agent in both
  scopes they add one NOTICE `GLOBAL_ASSET_OVERLAP` naming each `<kind> <asset-id> (<agent>)`, with the host's
  documented precedence in `[DETAIL]` where one is documented. An absent or unreadable global receipt adds nothing
  and fails nothing. Subagents are included because Codex and Antigravity document no precedence for either kind.
  Global sync and status read no workspace (no project registry).
- **D8 Configuration**: the global `config.toml` accepts the selection (`[presets]`), `agents`, bundle variables and
  `[subagents]` tables of the workspace schema; any other table is refused with `CONFIG_INVALID`. It is
  maintained by `add --global` and `remove --global` or by hand.
- **D9 Verification**: `just test-dist` stays standalone without `devkit-agt`. Every test that can reach the global
  root sets `HOME` and `XDG_CONFIG_HOME` to temporary directories; `tests/e2e/smoke.sh` gains a global section with
  an isolated `HOME` covering sync, prune, recovery, eligibility refusal, the contract citation and the overlap
  notice.

### Options compared

| Option | Immediate cost | Later cost | Reversibility | Verdict |
| --- | --- | --- | --- | --- |
| Minimal (mine): `--global` on four commands, layout parameter, one global map (D1-D9) | Moderate: layout threading through `devkit-dist` services | One more map entry per new host directory | Root path and flag are external contracts | Selected |
| Target structure (mine): a new `global` feature package and `devkit global` group calling the shared services | Higher: second use-case orchestration and a new feature edge in `.devkit/architecture.toml` | Two statements of the sync flow to keep in step | Same contracts plus a second command group | Rejected on structural coherence: it restates the sync flow and the verb set |
| Content-addressed generations (`moonshot` Design B) | High: store, generations, GC | Store maintenance | Rollback built in | Rejected: link mode is blocked by verbatim copies; no rollback requirement (`materials/20261211-dist-global-scope-moonshot.md`) |
| Keep the external script | None here | Dangling links, no ownership, every rename patched by hand | Trivial | Rejected: fails the goal |

### Non-Goals

- Extracting `devkit-essential` bundles or retiring `devkit-catalog:maintenance` (owned by `PROP-essential-package`).
- Implementing `devkit-dispatch`, `devkit codex`, `orchestrate-codex`, or changing the setup scripts and removing
  their legacy links (owned by `PROP-dispatch-package`).
- Modifying user-level host configuration, permissions, credentials, notification hooks or `~/.gemini/GEMINI.md`;
  the host configuration boundary of `CAP-DIST-agent-projections` stays.
- Projecting guidance blocks, seeded documents, `instruction`, `playbook`, `rule`, `workflow`, `gate` or `hook` assets
  into `$HOME`.
- Global overrides and `config --global` (question `q2`).
- Adopting, repairing or deleting files devkit does not own in host directories, including legacy links.

### Open items carried to Development

- Live discovery of `~/.agents/skills` by Codex and of `~/.gemini/config/agents/` by Antigravity is documented but not
  run on a host; Development records a manual host check in its final report.
- A globally installed skill whose body names `.devkit/managed/` paths still points at workspace paths; global scope
  does not rewrite bodies (bundle authors own standalone wording).

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr dist-global-scope "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept-plan dist-global-scope --by user --mode accept_only, run from the base
  checkout, records gate:plan-accept and status: accepted and merges the Planning branch; an eligible draft may
  instead be accepted with devkit spec proposal accept dist-global-scope --by user --direct --note on the base, without Planning.
  Development starts with devkit spec proposal handoff dist-global-scope.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-dist-global-scope --discard deletes the Planning branch unmerged.
-->
