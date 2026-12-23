---
id: UC-extend-adaptive-development
title: Extend adaptive development with a domain bundle
summary: "A domain bundle author declares, checks and pins an adaptive extension that adds domain roles, kernel role overlays, tier checks and a gate, so that a project selecting the kernel and the domain bundle runs its batches through them without editing kernel assets."
area: delivery
primary_actor: Domain bundle author (AI coding agent)
supporting_actors: [Project owner, Adaptive-dev coordinator, Domain and kernel role subagents]
status: active
capabilities:
  - CAP-DLV-adaptive-development
  - CAP-DLV-adaptive-kernel
entrypoints:
  - packages/devkit-development/src/devkit_adaptive/features/extensions/
  - packages/devkit-development/src/devkit_adaptive/features/plan/
---

# [UC-extend-adaptive-development] Extend adaptive development with a domain bundle

## 1. Goal

- **Goal**: make a domain's roles, checks, gate and document inputs part of adaptive development, so that every
  project selecting the domain bundle beside `development` gets them with no kernel edit and no per-project setup.
- **Scope**: the domain bundle's extension file and assets, the `devkit adaptive` kernel commands that resolve and
  apply it, and one batch of a consuming project.
- **Trigger**: a domain needs a role, a review or a check that the kernel roles and the project's own verification do
  not provide.
- **Preconditions**: the author maintains the domain bundle source; `devkit-development` is installed where the bundle is
  tested and where it is consumed; the consuming project uses the `adaptive-dev` approach.

## 2. Main Success Scenario

The illustrative domain is a game bundle; play-critic and engine-implementer are example role IDs, and the field
formats are `DESIGN-adaptive-extension-schema`.

1. The author adds a domain subagent role: the bundle ships the play-critic contract as an ordinary subagent asset,
   declares one role entry naming that subagent and names it from a playtest gate (`CAP-DLV-adaptive-kernel`).
2. The author overlays a kernel role: the bundle ships the engine-implementer bundle role file, which only narrows
   authority, and declares a role entry extending the kernel `implementer` with that file (`CAP-DLV-adaptive-kernel`).
3. The author declares the domain's task and batch checks with the paths they apply to, the Host-only paths (literal
   prefixes, or with `schema = 2` patterns such as `docs/materials/*/status.md`), the ignored asset paths, the entry
   documents and routes and the extra current-context heading (`CAP-DLV-adaptive-kernel`).
4. The author checks the unsynced bundle source's extension; the system reports no finding
   (`CAP-DLV-adaptive-kernel`).
5. The author pins the resolved task, batch and gate plans of the bundle source in snapshot tests of the bundle's own
   repository; the system prints byte-identical output on every run (`CAP-DLV-adaptive-kernel`).
6. The project owner selects the domain bundle beside `development` and syncs; every role, check and gate of the
   extension is active with no further step, and the project adds its complete verification as a batch check in its
   configuration (`CAP-DLV-adaptive-kernel`).
7. The coordinator resolves the extensions at the start of product work; the system prints the kernel and domain
   roles, the merged checks, the gate, the routes and the headings with project-relative paths
   (`CAP-DLV-adaptive-kernel`).
8. The coordinator runs a batch: it snapshots each task's boundary and lists engine-implementer in every
   `implementer` brief, audits each return and runs the task checks the plan lists for its changed paths, then runs
   the batch plan's checks, reviewer and documenter with the document targets, and calls the playtest gate when a
   route or its judgment asks for it (`CAP-DLV-adaptive-kernel`).
9. The coordinator updates the current-context record with the kernel and domain headings and the `Source:` commit;
   the system reports the record valid and current, and the batch lands (`CAP-DLV-adaptive-kernel`).

## 3. Extensions

- **4a.** The extension has a missing referenced document or `bundle:` script, a domain role subagent the bundle does
  not ship, an unknown `extends` target, a check without a command, a gate role naming no role, a malformed
  Host-only pattern or a Host-only pattern under `schema = 1`: the system reports
  every item with `ADAPTIVE_EXTENSION_INVALID` in one run; an unknown schema is reported alone, because the rest of the
  file is not read. The author corrects them and resumes at step 4.
- **4b.** The author also asks for command resolution and a check's command is not found on the machine: the system
  reports it with `ADAPTIVE_COMMAND_UNRESOLVED`; the author fixes the command or the machine and resumes at step 4.
- **6a.** The project owner turns a domain entry off: the project's `disable` list names the play-critic role, and
  the resolved extension omits it, from the playtest gate's roles too; an ID naming no entry, or naming a kernel role
  such as `reviewer`, fails the check with `ADAPTIVE_EXTENSION_INVALID`; resumes at step 7.
- **6b.** The project owner changes a domain entry in place: a `devkit override` of the extension or role file is read
  instead of the managed copy; resumes at step 7.
- **6c.** The project owner deselects the domain bundle and syncs: none of its entries is resolved; the use case ends
  with the kernel alone.
- **7a.** Two entries define the same role ID, a kernel role ID such as `implementer` included, the same gate name,
  the same check ID in one tier or gate, or the same route condition: the system refuses with
  `ADAPTIVE_EXTENSION_CONFLICT` naming both sources and prints no merged result; the author or project owner renames
  one, or disables the bundle entry, and resumes at step 7.
- **8a.** A returned task changed a path outside its scope, a Host-only path, a file dirty at assignment, or committed
  without commit authority: the audit exits with `ADAPTIVE_BOUNDARY_VIOLATION`; the coordinator returns the task for
  bounded repair under a new snapshot and resumes at step 8.
- **8b.** The project configures no batch check: the batch plan warns `ADAPTIVE_PROJECT_CHECK_MISSING`; the coordinator
  still runs the project's complete verification and resumes at step 8.
- **8c.** A changed path is owned by no current document and is under no ignored prefix: the batch plan lists it as
  uncovered; the documenter documents it or the coordinator records it as `undocumented`; resumes at step 9.
- **8d.** The coordinator names a gate no source declares: the system refuses with `ARGUMENT_INVALID`; resumes at
  step 8.
- **9a.** The record misses a kernel or domain heading or its `Source:` line, or names a non-hexadecimal value such as
  `HEAD` or a branch on it: the system fails with
  `ADAPTIVE_CONTEXT_INVALID` naming the template headings, or for a non-hexadecimal value the commit to record; the coordinator completes the record and resumes at step 9.
- **9b.** Work after the recorded `Source:` commit changed other paths, or the commit ID resolves to no commit or is no
  ancestor of HEAD: the
  system warns `ADAPTIVE_CONTEXT_STALE` naming the commit to record; the coordinator updates the `Source:` line and
  resumes at step 9.

## 4. Postconditions

- **Success guarantee**: the domain bundle carries a checked extension pinned by its own tests; the consuming project
  resolves the domain roles, overlays, checks and gate together with the kernel; the landed batch passed its domain
  checks, and the current-context record names its domain headings and the landed `Source:` commit. No kernel asset
  changed.
- **Minimal guarantee**: a refused or invalid extension yields no merged result; the kernel commands leave tracked
  files, the index and every worktree's status unchanged; a failing batch does not land.

## 5. Acceptance Criteria (Given / When / Then)

Rules: `CAP-DLV-adaptive-kernel#extension-discovery`, `CAP-DLV-adaptive-kernel#extension-conflicts`,
`CAP-DLV-adaptive-kernel#extension-validation`, `CAP-DLV-adaptive-kernel#command-resolution`,
`CAP-DLV-adaptive-kernel#unsynced-bundle-input`, `CAP-DLV-adaptive-kernel#resolved-plan`,
`CAP-DLV-adaptive-kernel#project-check-warning`, `CAP-DLV-adaptive-kernel#uncovered-paths`,
`CAP-DLV-adaptive-kernel#boundary-audit`, `CAP-DLV-adaptive-kernel#glob-scope`, `CAP-DLV-adaptive-kernel#context-check` and
`CAP-DLV-adaptive-kernel#context-staleness`.

### Scenario 1: Resolves a domain extension in a consuming project

- **Covers**: main success scenario
- **Given**: a synced project selecting `development` and a domain bundle whose extension declares a play-critic role
  on its own subagent, an engine-implementer overlay of `implementer`, a task check on `src/` and a playtest gate
- **When**: `devkit adaptive extensions show --format json` runs
- **Then**: it exits `0` and lists the five kernel roles, play-critic, engine-implementer extending `implementer`, the
  task check and the playtest gate, with the overlay file under `.devkit/managed/<bundle>/roles/`

### Scenario 2: Pins an unsynced bundle plan

- **Covers**: main success scenario, step 5
- **Given**: the domain bundle source directory outside any devkit project
- **When**: `devkit adaptive plan --bundle <dir> --tier task --paths src/engine/physics.gd --format json` runs twice
- **Then**: both runs exit `0`, list the task check covering `src/` with its `argv` mapped under `<dir>`, and print
  byte-identical output

### Scenario 3: Reports every invalid extension item in one run

- **Covers**: 4a
- **Given**: a schema 1 extension with an overlay whose `file` is missing, a task check without `argv` and a gate
  naming the role `no-such-role`
- **When**: `devkit adaptive extensions check --bundle <dir>` runs
- **Then**: it exits `1` and reports three `ADAPTIVE_EXTENSION_INVALID` items; with `schema = 2` instead it reports
  one

### Scenario 4: Reports an unresolved check command

- **Covers**: 4b
- **Given**: a valid extension whose batch check `argv[0]` names a program not installed on the machine
- **When**: `devkit adaptive extensions check --bundle <dir> --resolve-commands` runs
- **Then**: it exits `1` with `ADAPTIVE_COMMAND_UNRESOLVED` naming the check

### Scenario 5: Disables a domain role

- **Covers**: 6a
- **Given**: the consuming project with `disable = ["play-critic"]` under `[tool.devkit-adaptive]`
- **When**: `devkit adaptive extensions show` runs
- **Then**: it exits `0`, lists no play-critic role and lists the playtest gate without it; with
  `disable = ["no-such-id"]` or `disable = ["reviewer"]`, `devkit adaptive extensions check` exits `1` with
  `ADAPTIVE_EXTENSION_INVALID`

### Scenario 6: Reads an overridden extension

- **Covers**: 6b
- **Given**: the consuming project holds `.devkit/overrides/<bundle>/adaptive/extension.toml` with a task check the
  managed copy lacks
- **When**: `devkit adaptive extensions show` runs
- **Then**: it exits `0` and lists the override's task check

### Scenario 7: Drops a deselected bundle's entries

- **Covers**: 6c
- **Given**: the project deselected the domain bundle and synced
- **When**: `devkit adaptive extensions show` runs
- **Then**: it exits `0` and lists the five kernel roles and only the project table's entries

### Scenario 8: Refuses a duplicate role ID

- **Covers**: 7a
- **Given**: the project table declares an overlay role whose `id` equals the domain bundle's engine-implementer
- **When**: `devkit adaptive extensions show` runs
- **Then**: it exits `1` with `ADAPTIVE_EXTENSION_CONFLICT` naming the bundle and `project`, and prints no merged
  result; an overlay with `id = "implementer"` is refused the same way, naming `kernel` and its source

### Scenario 9: Returns an out-of-scope task for repair

- **Covers**: 8a
- **Given**: a task snapshotted with scope `src/engine/` that then changes `project.godot`, a Host-only path
- **When**: `devkit adaptive boundary audit --task <id>` runs
- **Then**: it exits `1` with `ADAPTIVE_BOUNDARY_VIOLATION` reporting the `hub-only` finding

### Scenario 10: Warns about a missing project check and lists uncovered paths

- **Covers**: 8b, 8c
- **Given**: a project with no batch check in `[tool.devkit-adaptive]` and a batch that changed `src/new_system.gd`,
  owned by no document, and `assets/sprite.png` under an ignored prefix
- **When**: `devkit adaptive plan --tier batch --base <batch base>` runs
- **Then**: it warns `ADAPTIVE_PROJECT_CHECK_MISSING`, lists `src/new_system.gd` as uncovered and does not list
  `assets/sprite.png`

### Scenario 11: Refuses an undeclared gate

- **Covers**: 8d
- **Given**: no source declares a gate named `release`
- **When**: `devkit adaptive plan --tier gate:release --paths src/` runs
- **Then**: it exits `2` with `ARGUMENT_INVALID`

### Scenario 12: Rejects a record without the domain heading

- **Covers**: 9a
- **Given**: an extension adding the heading "Play evidence index" and a current-context record without it
- **When**: `devkit adaptive context check` runs
- **Then**: it exits `1` with `ADAPTIVE_CONTEXT_INVALID` whose fix names the template headings

### Scenario 13: Warns about a stale record

- **Covers**: 9b
- **Given**: a record whose `Source:` commit is followed by a commit changing `src/engine/physics.gd`
- **When**: `devkit adaptive context check` runs
- **Then**: it exits `0` with the `ADAPTIVE_CONTEXT_STALE` warning naming the commit to record

### Scenario: One explicit task leaves the project default intact

- **Given** a project with `development:core` and docs selected,
- **When** a developer starts a new `/spec` task under Adaptive or a new `/adaptive-dev` task under SDD,
- **Then** the task follows the explicit entry. A subsequent ordinary request follows the project default.
  Resuming the earlier task still uses its original evidence.
- **Covers**: task choice and continuation under `CAP-DIST-sync-and-transactions`.
