---
id: CAP-DIST-workspace-ownership
title: "Workspace Ownership & Overrides"
summary: "Shared and checkout-local ownership of managed assets, presentation preferences, guidance and project overrides."
area: distribution
status: active
entrypoints:
  - packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/workspace.py
  - packages/devkit-dist/src/devkit_dist/features/project/services/presentation.py
  - packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py
  - packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/guidance_block.py
created_at: 2026-10-17
usecases:
  - UC-snapshot-bundle-sources
---

# [CAP-DIST-workspace-ownership] Workspace Ownership and Overrides

## 1. Consumer Workspace Layout

```text
.devkit/
  .gitignore              # Seeded ignore rules plus managed /config.local.toml entry; preserves other rules (Git-tracked)
  config.toml             # Project configuration: selection, agents, module tables (Git-tracked)
  config.local.toml       # Optional checkout preferences; ignored and never receipt-owned
  generated.toml          # Optional generated-file registry of `devkit generated` (Git-tracked)
  installation.json       # Receipt: packages, selection, file hashes & modes (Git-tracked)
  managed/<bundle>/       # Upstream copies and rendered Markdown template outputs (generated)
  overrides/
    <bundle>/             # Full file replacements for managed assets (Git-tracked)
    .baseline/<bundle>/   # Upstream copies taken at create/accept, for `override diff` (Git-tracked)
  transient/
    lock                  # Project lock (fcntl.flock): exclusive for writers, shared for readers (a reader on a read-only file system reads without it)
    sync-journal.json     # Write-ahead journal of an unfinished transaction
    seen-bundles.json     # Installed bundles this clone was told about (BUNDLE_UNSELECTED is announced once)
    deployed.json         # Last deployed signatures and personal destination provenance
    local-render.json     # Personal signatures bound to canonical receipt and effective variables
<agent native paths>      # Projected native assets (.agents/, .codex/, .claude/)
AGENTS.md                 # Project-owned; only the DEVKIT:START/END block inside it is managed (Git-tracked)
<seeded targets>          # Files a seeded document asset wrote once; project-owned (Git-tracked)
```

## 2. Ownership Categories and Invariants

The user-global installation applies the foreign-file and user-modification rules to its own destinations
(`CAP-DIST-global-scope`).

Selected lifecycle `hook` assets add one scoped ownership category: exact matcher groups in the shared
`.codex/hooks.json`, recorded under `host_hooks` rather than `files`. All foreign entries remain project-owned;
edited or missing owned groups conflict, and removal MUST NOT adopt or delete foreign entries. Planning, writes
and rollback MUST use the same transaction. Sync MUST NOT change host trust and permission settings.
See `CAP-HOST-lifecycle-observation`.

1. **Project configuration (`.devkit/config.toml`)**: owned by the developer. `devkit sync` MUST NOT edit it on
   its own; only the selection commands (`devkit add`, `devkit remove`, and `devkit sync` selection flags without
   `--no-save`) edit `agents` and `[presets]`, preserving unrelated tables, comments and formatting. A selection
   command that creates the file writes the commented template with it, and `devkit config template` adds the parts
   of the template the file lacks, never changing a line
   (`CAP-DIST-sync-and-transactions`). The receipt MUST NOT claim it. Its schema, the template renderer and the receipt
   format belong to `devkit-dist`; the reserved harness tables (`[rules]`, `[workflow]`, `[gates]`, `[worktree]`,
   `[integration]`) to the engines of `devkit-agt`, which contribute their commented templates through the
   `devkit.config_tables` entry points (`ADR-package-ownership-and-release-version`).
2. **Managed assets (`.devkit/managed/<bundle>/`)**: generated files, regenerated deterministically by `devkit sync`.
   Ordinary files cache upstream bytes at their original relative paths. Supported `.md.jinja` sources instead
   produce rendered `.md` files using declared project inputs, after resolving raw project overrides;
   see `CAP-DIST-manifest-spec` and `CAP-DIST-sync-and-transactions`.
3. **Native projections**: copied or rendered files in agent directories
   (`CAP-DIST-agent-projections`), tracked by path, SHA-256 and mode in the receipt.
4. **Foreign files**: Except for the six fixed guides below, devkit MUST manage only files recorded
   in the receipt and preserve every other file. A
   planned write onto an existing file the receipt does not record MUST abort the sync before any write
   (`unowned destinations already exist: <paths>`, `SYNC_CONFLICT`), unless the file is identical to the desired
   content (bytes and execute bit): such a file (for example a Git-ignored projection left on disk when the receipt
   was reset) is adopted into the receipt without a write. One `SYNC_CONFLICT` MUST name every conflicting path of the
   sync: unowned files, user-modified files and the guidance block. Files under `.devkit/managed/` that neither the
   receipt nor the inventory owns MUST be left untouched and reported as `stray` (`MANAGED_FILE_STRAY`): they are never
   deployed or removed, but consumers scanning the directory could pick them up. Project-owned content SHOULD be placed
   outside the managed root (custom rules under a `--rules-dir`, overrides under `.devkit/overrides/`).
   - **Fixed guides**. Only the six destinations in `CAP-DOCS-docs-bundle` use the ownership
     marker in `DESIGN-starter-origins`. Sync MUST create absent guides and may replace only the
     exact packaged body or an intact generated copy for that path. Other bytes and unsafe paths
     MUST cause a conflict before writes. Deselecting the asset leaves these guides in place.

5. **User modifications**: a deployed file whose content or execute bit differs from its receipt signature is a
   user modification, unless it is identical to the desired content (nothing to write) or to the signature this
   clone's last sync left in `.devkit/transient/deployed.json`. The receipt is committed but the files it records are
   Git-ignored: a pull that moves the receipt leaves each untouched file as the clone's last sync wrote it, and such a
   **stale** file is updated (or removed, when nothing desires it any more) like any other owned file. Other
   permission bits (`0664` under umask `002`, `0600`) are never part of a signature. A clone without the local record
   (a fresh clone, or one that never synced) judges by the receipt alone.
   - Still desired: the sync MUST abort before any write (`SYNC_CONFLICT`, naming every such file).
   - No longer desired (package removal, deselection, preset narrowing, an asset removed or renamed upstream): the
     file is an **orphan**. It stays on disk, is dropped from the receipt's `files`, and the sync continues with an
     `ORPHAN_LEFT` warning naming it; the user deletes or moves it. From the next sync on, an orphan under
     `.devkit/managed/` is a stray file.
   - Sync MUST delete only files byte-for-byte identical to their recorded signature.
6. **Host guidance block (root `AGENTS.md`)**: the host guidance block (`ARCH-08-2-resource-taxonomy`) between
   `<!-- DEVKIT:START -->` and `<!-- DEVKIT:END -->`.
   - Content: a `devkit get-context` rule naming only bundles with context sources
     (`CAP-DIST-context-and-playbooks`), then one line stating that `devkit sync` manages the block, that edits go
     outside its markers and that managed and projected files are never edited by hand (change the source bundle or
     use `devkit override`), then the selected `guidance` fragments ordered by bundle name and asset id; the block
     lists no installed-bundle inventory. Deterministic for a given
     selection, source content and template inputs. A project MUST change a fragment with `devkit override create <bundle>:<asset>`, never inside
     the markers. Instructions are cited by the path agents read (§3).
   - Context requirement: WHEN selected bundles have no context sources, the block MUST state that no installed
     bundle needs a context load. Mixed selections name only required bundles for loading, once per agent
     context and again after context loss, and add that other installed bundles need no load. WHEN a selected skill of a bundle named in that context line sets
     `context_prerequisite = false`, the line MUST end with the sentence
     `A skill without a context prerequisite needs no load.`; the sentence MUST NOT appear otherwise, and never in
     the no-load-required form. An empty selection retains selection guidance
     (`packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`).
   - Placement: the file is created when absent, the block appended when it has no markers, and replaced in place
     otherwise. Bytes outside the markers are project-owned. Each marker stands on a line of its own; a marker
     elsewhere, or more than one of either, is malformed and MUST stop the sync (`GUIDANCE_BLOCK_INVALID`). The block is
     written with the file's line ending, and its digest is taken over LF line endings, so a line-ending conversion
     is not an edit.
   - Ownership: the receipt records the block's SHA-256 under `guidance_block`. A block whose digest differs is a
     user modification and MUST abort the sync before any write, unless it is identical to the block this sync writes
     or to the block a plain `devkit sync` writes from the configuration's own selection (a merge into a checkout
     whose receipt is Git-ignored carries the block but not its digest): such a block is devkit-owned, and the sync
     records the digest of the block it writes. The receipt's recorded selection is never compared. `devkit status`
     applies the same rule. A deleted block is written again; markers the receipt does not know are an unowned
     collision, unless the block between them is exactly the one sync writes, which is adopted without a write.
   - `AGENTS.md` MUST be a regular file while the block is managed; a symlink stops the sync (`WORKSPACE_UNSAFE`:
     make `AGENTS.md` the file and point other names at it, or set `guidance_block = false`).
   - `guidance_block = false`: on that transition the receipt stops recording the block. A block whose digest still
     matches is removed (the file too, when nothing else is in it), and only the blank line sync added goes with it:
     project text on both sides stays a paragraph apart. An edited block is left in place with an `ORPHAN_LEFT`
     warning. With no recorded block, sync MUST NOT read `AGENTS.md`.
   - Sync MUST NOT write `CLAUDE.md`; the project points it at `AGENTS.md` with its own symlink or include line.
7. **Seeded files (write-once scaffolding)**: the `target` of a seeded `document` asset
   (`CAP-DIST-manifest-spec`).
   - A seeded file MUST be written only when the destination does not exist, as a `seed` action through the same journal
     as every other write. An existing file there is not a collision; it is left alone. Before the first seed (while the
     receipt does not record the path under `seeded`), a directory or symlink at the target, two selected bundles
     seeding one path, or a seeded path equal to a managed or projected destination MUST stop the sync before any write.
   - Once recorded, the path is project-owned. Sync MUST NOT compare, update, remove or hash-check it, even
     under `sync --check`, and checks presence for ownership, so whatever the project puts there (an edit, a symlink, a
     directory) never fails `sync` or `status`; deselecting the bundle leaves it. One deleted while its asset is
     still selected is seeded again by the next plain sync (until then `sync --check` exits `1`).
     An equivalent project architecture chapter counts as present under `CAP-DIST-sync-and-transactions`.
     Sync may read chapter identities to decide whether to seed a missing path. `sync --locked`
     MUST NOT write it and does not fail for it. One deleted below a directory the project replaced by a symlink stays
     missing: devkit MUST NOT write through a project symlink, and neither sync fails for it.


   - The receipt records the selected asset and each configured seed path under `seeded`, never under `files`; the record is
     informational. Seeded files are never receipt-verified context files; a bundle's declared context document
     directory (`context_documents`, `CAP-DIST-context-and-playbooks`) and the directories a
     `devkit.context_documents` provider lists for it may still list the project files in them, seeded ones
     included, read from the workspace without a hash check.
8. **Git policy**: a project MUST commit `.devkit/config.toml`, `.devkit/generated.toml`, `.devkit/overrides/`,
   `.devkit/installation.json`, `.devkit/.gitignore`, the root `AGENTS.md`, generated guides and seeded files. `devkit sync --check`
   and `sync --locked` fail on a stale or missing receipt (`RECEIPT_STALE`), and `devkit generated check` reports
   the built-in `devkit-receipt` artifact as `GENERATED_STALE` (`CAP-GEN-tracked-artifacts`).
   - `.devkit/managed/` and `.devkit/transient/` are ignored by `.devkit/.gitignore`. A writing sync seeds it when
     it is absent (a `seed` action, so `sync --check` exits `1` until then) and preserves project comments/rules afterwards. Every writing sync MUST manage exactly `/config.local.toml`, appending it when absent; other existing entries are not rewritten. A deleted file is seeded again. The receipt never records it.
   - Native copies (`.agents/`, `.codex/`, `.claude/`) live beside project-owned files, so ignoring them is left to
     the repository's own `.gitignore`; devkit MUST NOT modify the repository's `.gitignore` or the Git index. Sync MUST
     diagnose native files from its desired installation that are untracked and not effectively ignored
     (`PROJECTION_NOT_IGNORED`), and desired or previously owned native files present in the index
     (`PROJECTION_TRACKED`). These warnings identify only actual owned files, never neighboring project files.
     Removed untracked projections need no ignore warning. See CAP-DIST-sync-and-transactions for output limits.

## 3. Project Overrides and Drift Review

An override customizes an upstream asset without a fork. It is a set of complete files under
`.devkit/overrides/<bundle>/<path in the bundle>`, not patches: agents and tools read and edit them as ordinary files,
and upstream line shifts cannot make them fail to apply.

Template overrides keep raw `.md.jinja` sources and baselines at the original bundle-relative paths. The sync
chooses the upstream or override source, renders and validates it into managed `.md` output; receipt asset paths,
guidance, `get-context` and role contract citations name that rendered file, also when the raw source is
overridden, and its final bytes MUST match the canonical receipt or validated local render ledger. Raw override
provenance is recorded separately. Skill entry and supporting Markdown templates follow the same contract; native
skill projections receive rendered filenames and contents. A non-template override keeps its override path and
ownership: it is cited by that path. Changes to a raw template or its variables require a sync before consumers read
their effect. Raw-source override digests and upstream drift checks remain independent of template inputs and final
output hashes.

### Creating an Override

`devkit override create <bundle>:<asset>` copies every upstream file of the asset (all files of a skill or directory
source) to `.devkit/overrides/<bundle>/...` and to `.devkit/overrides/.baseline/<bundle>/...` as ordinary
`0644`/`0755` files, then synchronizes, all under one project lock; when the sync fails before it commits, the
override files are put back as they were (a failure after the commit leaves them, since the receipt cites them). The
bundle MUST be selected and the asset part of its selected presets; seeded assets MUST NOT be overridden.
The command MUST refuse `docs:area-guides` even with `--force`. Sync MUST also reject manually placed
overrides of those guides. Keep project additions in adjacent `LOCAL.md` files. The current
upstream digest becomes the recorded baseline. `--force` overwrites existing override files, and with them the
baseline, so drift recorded against the old one is gone.

An override replaces individual files: files missing from the override directory are read from upstream, and extra
files are ignored. For ordinary assets, projections, `get-context` and playbook search read the override in place of the upstream file.
A symlink anywhere on an override path (`.devkit/overrides` itself, a bundle directory, a file) MUST stop the sync
before any write (`WORKSPACE_UNSAFE`): override content never comes from outside the project.

### Drift Detection

The first sync that sees an override records it in the receipt under `overrides.<bundle>.<asset>`:
`baseline_upstream_sha256` is a digest over **every** upstream file of the asset (SHA-256 of the sorted
`path NUL sha256` lines), `override_sha256` the same over the override files, and `relative_path` names the asset
(its authored `SKILL.md` or `SKILL.md.jinja` entry, file or directory source).

On every sync the current upstream digest is compared with the baseline. Because it covers every file, a change to a
skill's script is drift even when only its `SKILL.md` is overridden. On drift the override stays projected and:

- WHERE `override_drift = "warn"` (default), the sync MUST report one `OVERRIDE_DRIFT` warning for every drifted
  override:
  ```text
  [WARN]   (OVERRIDE_DRIFT) upstream drift behind an override: starter:development
  [ACTION] CONTINUE — The operation succeeded; do not retry or undo it. Tell the user ([REPORT] when present); run [FIX] only when they ask.
  [TARGET] .devkit/overrides/starter/development.md
  [FIX]    uv run devkit override diff starter:development
  [REPORT] Upstream changed an asset this project overrides; whether to merge the change into the override (review the diff, then accept it) or keep the override as it is
  [DETAIL] uv run devkit override accept starter:development
  ```
  `[TARGET]` names the workspace-relative override files. With several drifted overrides `[FIX]` is
  `uv run devkit override list` and `[DETAIL]` gives each one's `override diff` and `override accept` command.
- WHERE `override_drift = "block"`, the sync MUST abort before any write with the same advisory as an error
  (`INTERACTION`: whether an override takes over an upstream change is the user's decision). A project SHOULD
  choose it where an override shadows governance content (rules, gates, workflows); `warn` keeps prose upgrades flowing.

`devkit status` follows the same policy: under `warn` drift is the `OVERRIDE_DRIFT` warning under `notices` (exit
`0`, `1` under `--strict`), under `block` it is listed under `errors` and status exits `1`. Both report drift only for deployed
assets: the record of an asset that is not deployed (its bundle deselected, its preset narrowed) is kept while its
override files remain, and its drift is reported once it is selected again. For an asset its bundle no longer has,
or whose bundle is no longer installed, that means files under the record's own override path (the skill directory
for a skill), whatever other overrides the bundle has. `devkit remove <bundle>` MUST leave the bundle's override
directory in place and name it in an `OVERRIDE_RETAINED` notice (the directory as `[TARGET]`; `[FIX]` selects the bundle
again with the presets it deployed, `uv run devkit add <bundle>:<preset>`, which applies them; deleting the directory
drops them, its `[DETAIL]`).

Overrides resolve by bundle name and path. When an asset belongs to another bundle than the one an override names
(an override of `devkit:devkit-run`, an asset of the `harness` bundle), the override does not apply: the asset
deploys from upstream, the override files stay in place with their record while they remain, and the project
SHOULD re-create the override with `devkit override create <bundle>:<asset>` under the asset's bundle. An override of an asset that keeps its
bundle and path but loses content keeps applying, with drift reported, until the project reconciles it.

### Reconciliation

- `devkit override diff <bundle>:<asset>` returns, for each overridden file and each upstream file changed since the
  baseline copy, `upstream_diff` (baseline copy to current upstream: what upstream changed) and `diff` (current
  upstream to the override: what the project changed). A diff is `null` when there is nothing to compare (no
  baseline copy, a file that is not overridden, a non-UTF-8 file). The result also carries `drift_detected`; the
  digests stay in the receipt, as for `devkit override list`. An agent merges the upstream changes into the override files.
- `devkit override accept <bundle>:<asset>` then records the current upstream digest as the baseline, refreshes the
  baseline copies and synchronizes under the same lock, as `create` does, so the merged override files are deployed
  and recorded and `sync --check` passes; the sync's notices are returned with the result. IF that sync fails before it
  commits, THEN the baseline copies and the receipt MUST be put back. Under `override_drift = "block"`, while other
  deployed overrides still drift, it only records the baseline (the baseline copies and the receipt record, rolled back
  together on failure) and deploys nothing, since a sync would place their upstream changes beside stale override files;
  it returns the `OVERRIDE_SYNC_DEFERRED` notice naming the remaining overrides, with their
  `uv run devkit override diff` and `override accept` commands as its fix and details, as for `OVERRIDE_DRIFT`. Until
  then `sync --check` may report pending work. The accept that leaves no drift synchronizes. IF the asset has no
  tracked override, THEN `accept` MUST fail.
- `devkit override remove <bundle>:<asset>` deletes the override files of the asset's upstream files and the
  baseline files, prunes empty directories and synchronizes the upstream sources (rendered for templates), under one lock with the same
  rollback as `create`; the receipt entry disappears with that sync. Any other project file under the asset's override
  paths MUST stay and be reported as an `ORPHAN_LEFT` warning. For a tracked override of an asset its installed bundle
  no longer has (removed or renamed upstream), or has at another path (as a kind change does), it deletes
  every file under the recorded override path and its baseline, other project files there included, and the sync drops
  the record.
- Until `remove` reconciles such a kept record, `override list` reports it with `drift_detected: false`, since no
  current upstream digest exists, and `override diff` and `override accept` refuse with `SELECTION_INVALID` (asset
  not found, or no override found for a moved asset). Every `override list` entry MUST carry `orphaned`: `true` exactly for the records the
  `OVERRIDE_ORPHANED` warning below names, `false` for every other entry.
- Every sync (`--dry-run`, `--check` and `--locked` included, and the syncs the selection and override commands run)
  MUST report the kept records no installed bundle ships an asset for at the recorded path in one `OVERRIDE_ORPHANED`
  warning under `notices`: the asset is gone, or it moved to another path, as when its kind changes from instruction
  to playbook. The record of a moved asset is kept while files remain under its recorded override path; sync never
  moves override files, and re-points a record to the asset's current kind and path only when override files exist
  there. The message names each `<bundle>:<asset>`, a moved one followed by
  `(<old kind> <old path> is now <new kind> <new path>)`, and `[TARGET]` each record's override path, both sorted by
  bundle, then asset; `[FIX]` is `uv run devkit override list` and each `[DETAIL]` the `override remove` command of an
  override whose bundle is still installed. It changes no exit code except under `--strict`. A record of an asset its
  installed bundle still ships at the recorded path but does not deploy (bundle deselected, preset narrowed) is not
  orphaned; a kind change that keeps the path keeps the override applying, and sync records the new kind, deployed
  or not. Nor is a
  record under a bundle whose package fails to load orphaned; override files no sync has recorded are not checked.


## Checkout-local ownership

`.devkit/config.local.toml` and `.devkit/transient/local-render.json` belong only to this checkout. Sync MUST refuse
tracked local configuration or personal outputs and effective ignore negations with `CONFIG_LOCAL_NOT_IGNORED`
(exit 2), naming the source path and required ignore/index action. It MUST NOT change the Git index. Dry-run/check
report the ignore edit; locked sync MUST refuse a required `.devkit/.gitignore` change. Projects tracking native
projections MUST explicitly untrack and ignore the affected outputs before personalization. Personal variables MUST NOT alter constitutions or guidance. The receipt, root
guidance, seeds and shared config MUST stay canonical; see `CAP-DIST-sync-and-transactions`.

## Presentation preference ownership

`presentation.language` belongs to shared configuration with an optional ignored checkout-local override, using
the same copy-and-diverge worktree semantics as other allowed local preferences. Core owns its validation,
resolution, fallback warning, source metadata and precedence (`CAP-DIST-sync-and-transactions`).
Canonical asset planning MUST use shared preferences; eligible personal rendering uses effective preferences and local
ledger evidence. The preference MUST NOT authorize a tracked output write, a forbidden asset difference or execution.

## Generated Snapshot Sources and Overrides

`CAP-DIST-in-repo-bundles` §7 owns generated snapshot sources inside local content packages, their boundary with
project overrides and what snapshot operations may write.
