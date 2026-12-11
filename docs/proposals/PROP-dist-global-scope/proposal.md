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
    - pyproject.toml
    - scripts/module.sh
    - scripts/dist_only.sh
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
- **Q3 (Eligibility guard and foreign-file ownership)**: answered by D4 and D5; the user decided the eligibility criterion, the
  refusal mode and the symlink policy (questions `q1`, `q6` and `q4`).
- **Q4 (Global `Role contract:` header and overlap notice)**: answered by D6 and D7; the user decided the notice scope
  (question `q5`).

## 3. Proposed Design & Impact

Extend `devkit-dist` (`ARCH-05-4-distribution-components`, `CAP-DIST-sync-and-transactions`,
`CAP-DIST-workspace-ownership`, `CAP-DIST-agent-projections`, `CAP-DIST-manifest-spec`) with a user-global
installation scope, owned by a new capability CAP-DIST-global-scope (planned). Rule drafts are in `target-docs.md`.
Where a decision waits on a question, the text states the recommended option and names the question; the fold of the
answer edits only that part.

### Planning decisions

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
  stays unchanged). Recorded in `PADR-dist-global-scope-root`. The transaction services take a layout value (root, state paths,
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

### Options compared

| Option | Immediate cost | Later cost | Reversibility | Verdict |
| --- | --- | --- | --- | --- |
| Minimal (mine): `--global` on four commands, home-rooted layout parameter, one global map (D1-D11) | Moderate: layout threading through `devkit-dist` services | One more map entry per new host directory | Root path and flag are callers' contracts; inside this repository they move locally | Selected |
| Target structure (mine): a new `global` feature package and `devkit global` group calling the shared services | Higher: second use-case orchestration and a new feature edge in `.devkit/architecture.toml` | Two statements of the sync flow to keep in step | Same contracts plus a second command group | Rejected on structural coherence: it restates the sync flow and the verb set |
| Content-addressed generations (`moonshot` Design B) | High: store, generations, GC | Store maintenance | Rollback built in | Rejected: link mode is blocked by verbatim copies; no rollback requirement (`materials/20261211-dist-global-scope-moonshot.md`) |
| Keep the external script | None here | Dangling links, no ownership, every rename patched by hand | Trivial | Rejected: fails the goal |

### Non-Goals

- Extracting `devkit-essential` bundles, marking shipped bundles `global_eligible` or retiring
  `devkit-catalog:maintenance` (owned by `PROP-essential-package` and each bundle's package).
- Implementing `devkit-dispatch`, `devkit codex`, `orchestrate-codex`, or changing the setup scripts and removing
  their legacy links (owned by `PROP-dispatch-package`).
- Modifying user-level host configuration, permissions, credentials, notification hooks or `~/.gemini/GEMINI.md`;
  the host configuration boundary of `CAP-DIST-agent-projections` stays.
- Projecting guidance blocks, bundle constitutions, seeded documents, `instruction`, `playbook`, `rule`,
  `workflow`, `gate` or `hook` assets into `$HOME`.
- Global overrides and `config --global` (decided by the user, `q2`); a follow-up proposal covers them if a need
  appears.
- Adopting, repairing or deleting files devkit does not own in host directories, including legacy links.
- A default install scope per preset: global installation is always an explicit `--global` call.

### Open items carried to Development

- Live discovery of `~/.agents/skills` by Codex and of `~/.gemini/config/agents/` by Antigravity is documented but not
  run on a host; Development records a manual host check in its final report (D11).
- A globally installed skill whose body names `.devkit/managed/` paths still points at workspace paths; global scope
  does not rewrite bodies. `global_eligible = true` is the bundle author's statement that the body is standalone.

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
