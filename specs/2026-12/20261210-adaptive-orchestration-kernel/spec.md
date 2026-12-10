---
id: SPEC-adaptive-orchestration-kernel
title: Recast adaptive-dev as a thin orchestration kernel
summary: 'Recast adaptive-dev as a thin orchestration kernel that domain bundles build on: lift the generic parts g-producer proved, remove the unused ledger, roles and templates, and tier verification and document sync.'
status: in-progress
created: 2026-12-10
related_capabilities:
  - CAP-DLV-adaptive-development
  - CAP-DLV-adaptive-assignments
  - CAP-DOCS-document-lookup
related_usecases:
  - UC-advance-an-idea
  - UC-import-third-party-agent-assets
workflow: sdd-spec-feature
---

# [SPEC-adaptive-orchestration-kernel] Recast adaptive-dev as a thin orchestration kernel

## 1. Problem Statement & Motivation

Handed off to Development on 2026-12-10 after the accepted Planning of adaptive-orchestration-kernel.
- **Preserved Materials**: `docs/materials/2026-12/20261210-adaptive-orchestration-kernel`
- Target Docs Blueprint: `PROP-adaptive-orchestration-kernel-target` (Living Spec targets for this plan and reconcile.md)
- Decisions: `ADR-adaptive-kernel-recast`, `ADR-adaptive-extension-points`, `ADR-adaptive-check-tiers`.

The only adaptive-dev consumer found installs no `adaptive-dev` bundle asset. Its delivery runs on a domain bundle
(g-producer) that re-implemented a dispatch boundary, a write-path audit, a resume-record check, tiered checks and
five neutral role contracts, while devkit ships an assignment ledger, six subagents, five skill-local overlays, an
import skill and a template that no reviewed repository uses
(`docs/materials/2026-12/20261210-adaptive-orchestration-kernel/20261210-adaptive-orchestration-kernel-evidence.md`).
A hand-maintained current-context file went stale. Two owners now hold one dispatch-boundary rule, and every new
domain bundle would re-implement it.

This change recasts the `adaptive-dev` bundle and `devkit adaptive` commands as a thin orchestration kernel: one
entry, five kernel role overlays, a structured current context and four small deterministic command groups
(`extensions`, `plan`, `boundary`, `context`). A domain bundle selected beside it extends the kernel through one
declared extension file and its own assets. Everything else the bundle and CLI ship is removed; breaking changes for
downstream users are accepted (user decision during Planning). The g-producer rebuild itself is g-foundation's
follow-up
(`docs/materials/2026-12/20261210-adaptive-orchestration-kernel/20261210-adaptive-orchestration-kernel-g-producer-rebuild.md`).

## 2. User Stories

- **US-1**: As an adaptive-development Host, I want per-task boundary records, a resolved check plan and a
  current-context check, so that I can dispatch many tasks, audit each return cheaply and land each batch with the
  complete guarantee and an accurate resume record.
- **US-2**: As a domain bundle author, I want to declare roles, overlays, tier checks, gates, document inputs and
  routes in one extension file and test it from my bundle's source, so that I customize adaptive development without
  forking or overriding kernel text.
- **US-3**: As a project owner, I want to enable a domain bundle by selecting it and to disable or add single
  entries in my project configuration, so that I control which roles and checks run.
- **US-4**: As a maintainer, I want the unused ledger, roles, import skill and presets removed, so that the bundle
  ships only what a consumer uses.

`UC-advance-an-idea` changes (resume from current context, hub-only roles, task and batch tiers); the new use case
UC-extend-adaptive-development is drafted in `target-docs.md`; `UC-import-third-party-agent-assets` is retired.

## 3. Non-Goals

1. **Scope Excluded**: the SDD spec path and `packages/devkit-spec/`; any `devkit docs` command change; g-foundation,
   g-producer and consumer sources; a new manifest asset kind or devkit-dist contract change; Python entry-point
   plugins; peer-to-peer role messaging, a runtime scheduler or agent bus; an expected-failure ledger or pre-declared
   red handoff; kernel use for SDD `session`-depth work (`/adaptive-dev` stays adaptive-dev-only); schema 1 path-owner
   mappings, evidence-tool lists, batch-tier review-role entries and added roles on a docs-bundle base; a command that
   writes `.devkit/adaptive-dev.md`; release manifests (`scripts/releases/`), which the release procedure records.
   - **When to Reconsider**: a second kernel-like bundle that needs build-time validation (manifest asset kind), or an
     observed need for SDD adoption of the approach-independent commands (separate proposal).

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Kernel bundle contents
- **Given** a project that selects `adaptive-dev:core` and runs `devkit sync`
- **When** the deployed assets are listed
- **Then** they are exactly the `adaptive-dev` entry skill with its references, the role files
  `.devkit/managed/adaptive-dev/roles/{planner,implementer,reviewer,documenter,clarifier}.md`, the current-context
  template and the pointer guidance; no subagent asset is deployed, `core` is the bundle's only preset, and no
  context or product document is seeded

### [AC-02] Removed surface
- **Given** the installed `devkit-adaptive` wheel
- **When** `devkit adaptive --help` runs and the bundle manifest is read
- **Then** the command groups are exactly `boundary`, `context`, `extensions` and `plan` (no `assignment`), and the
  manifest declares no `swarm-planner`, `swarm-worker`, `swarm-verifier`, `product-clarifier`, `product-researcher`,
  `usage-reviewer`, `adaptive-import` or `agent-asset-conversion` asset and no `agents` or `import` preset

### [AC-03] Extension discovery
- **Given** a synced project selecting `adaptive-dev` and a domain bundle that ships `adaptive/extension.toml` as a
  `document` asset, and a `[tool.devkit-adaptive]` table in `.devkit/config.toml` adding one batch check and
  `disable = ["<domain role ID>"]`
- **When** `devkit adaptive extensions show --format json` runs
- **Then** it exits `0` and prints the five kernel roles, the domain overlays and roles minus the disabled one, the
  task and batch checks (the project check after the domain checks), gates, `boundary.hub_only`, `docs.ignore`,
  `entry.read`, `entry.routes` and the current-context headings, with every extension path printed project-relative
  through the receipt's deployed asset path (an override's path when one exists)

### [AC-04] Extension conflicts
- **Given** two sources that define the same role ID, the same check ID in one tier or gate, or the same route
  condition
- **When** `devkit adaptive extensions show` or `check` runs
- **Then** it exits `1` with `ADAPTIVE_EXTENSION_CONFLICT` naming both sources and prints no merged result

### [AC-05] Extension validation
- **Given** an extension with an unknown `schema`, a missing referenced document, an `extends` target that is not a
  kernel role, a domain role whose `subagent` its bundle does not ship, a task-tier entry without `argv` or with a
  key outside `id`, `argv`, `paths`, `timeout`, and a `disable` ID naming no entry
- **When** `devkit adaptive extensions check` runs
- **Then** it reports each item with `ADAPTIVE_EXTENSION_INVALID` in one run and exits `1`; a valid extension exits `0`;
  with `--resolve-commands`, each check whose `argv[0]` does not resolve on the running machine is reported with
  `ADAPTIVE_COMMAND_UNRESOLVED` and exits `1`

### [AC-06] Unsynced bundle source
- **Given** a bundle source directory with `bundle.toml` and `adaptive/extension.toml`, outside any devkit project
- **When** `devkit adaptive extensions show|check --bundle <dir>` and `devkit adaptive plan --bundle <dir> --tier
  task --paths <p> --format json` run
- **Then** they read that source instead of a receipt and require no project or approach, print each extension path
  as the given `<dir>` joined with its bundle-source-relative path, and print byte-identical output across runs

### [AC-07] Resolved task plan
- **Given** task-tier checks whose `paths` prefixes cover some changed paths
- **When** `devkit adaptive plan --tier task --paths <p>...` runs, and again with `--base <rev>` or `--task <id>`
- **Then** it lists, in extension merge order, exactly the checks whose prefixes cover a given or changed path (an
  entry without `paths` always applies); with `--base` or `--task` it writes the changed-path list to
  `<git-common-dir>/devkit-adaptive/plan/<key>.changed` and prints `DEVKIT_ADAPTIVE_BASE` and `DEVKIT_ADAPTIVE_CHANGED`
  for each check; with `--paths` it prints no base

### [AC-08] Batch plan and document targets
- **Given** a batch whose changed paths include one covered by a current document's `entrypoints`, one covered by no
  document, and one under a `docs.ignore` prefix
- **When** `devkit adaptive plan --tier batch --base <rev>` runs
- **Then** it lists the batch checks, the `reviewer` and `documenter` roles with their extension overlays, the covering
  document for the first path and the second path as uncovered, and does not list the ignored path; with no
  project-level batch check it also warns `ADAPTIVE_PROJECT_CHECK_MISSING`

### [AC-09] Gate plan
- **Given** an extension declaring `gates.<name>` with roles and checks
- **When** `devkit adaptive plan --tier gate:<name> --paths <p>` runs
- **Then** it lists that gate's roles and matching checks; an undeclared gate name exits `2` with an input error

### [AC-10] Boundary snapshot
- **Given** a Git worktree
- **When** `devkit adaptive boundary snapshot --task <id> --scope <prefix>... [--commit] [--worktree <path>]` runs
- **Then** it writes one record under `<git-common-dir>/devkit-adaptive/boundary/` holding the worktree, HEAD, scope,
  commit authority and the digests of paths dirty at assignment, by atomic replace; a second snapshot of the same ID
  exits `1` with `ADAPTIVE_BOUNDARY_EXISTS` unless `--replace` is given; a glob, empty or outside-worktree scope exits
  `2`; tracked files, the index and every worktree's status are unchanged

### [AC-11] Scope overlap
- **Given** two recorded tasks whose literal scopes overlap on whole path segments (`.` covers the worktree; `src/a`
  does not cover `src/ab`)
- **When** `devkit adaptive boundary check` runs
- **Then** it reports the pair with `ADAPTIVE_SCOPE_OVERLAP` and exits `1`; disjoint scopes exit `0`

### [AC-12] Boundary audit
- **Given** a recorded task whose worktree then gains a changed path outside its scope, a changed
  `boundary.hub_only` path, a commit without commit authority and a change to a file dirty at assignment
- **When** `devkit adaptive boundary audit --task <id>` runs
- **Then** it reports each finding with `ADAPTIVE_BOUNDARY_VIOLATION` and exits `1`; a return inside its scope with no
  such change exits `0`

### [AC-13] Listing, clearing and corrupt records
- **Given** recorded tasks, one of whose records is not parseable
- **When** `devkit adaptive boundary list`, `audit` or `check` runs, and `boundary clear --task <id>`
- **Then** `list` prints each valid task with scope, worktree, HEAD and dirty state and no liveness claim, every
  command reports the unparseable one with `ADAPTIVE_BOUNDARY_RECORD_INVALID` naming the task and continues with the
  others, and `clear` removes exactly one record; an unknown task ID exits `1` with `ADAPTIVE_BOUNDARY_UNKNOWN`

### [AC-14] Current-context check
- **Given** `.devkit/adaptive-dev.md` with the kernel headings, any extension headings and a `Source: <commit>` line
  after its title
- **When** `devkit adaptive context check` runs
- **Then** it exits `0`; a missing kernel or extension heading, a missing `Source:` line or a missing file exits `1`
  with `ADAPTIVE_CONTEXT_INVALID` whose fix names the template headings; a commit in `Source..HEAD` changing a path
  other than the record, or a `Source` that is unresolvable or not an ancestor of HEAD, reports the warning
  `ADAPTIVE_CONTEXT_STALE` whose fix names the commit to record

### [AC-15] Approach independence and repository preservation
- **Given** a Git repository whose approach is `sdd` or unset
- **When** any kernel command runs
- **Then** it neither reads nor requires the approach value, and tracked files, the index and every worktree's status
  are unchanged (state lives only under the common Git directory)

### [AC-16] Entrypoint owner query
- **Given** documents whose `entrypoints` cover some workspace-relative paths
- **When** the public `devkit_docs.features.documents` owner use case runs for a set of paths
- **Then** it returns, per path, the current non-historical documents of the selected namespaces whose `entrypoints`
  overlap it, and the paths no document covers, by the same overlap rule `devkit docs list --file` uses, which now
  calls the same use case

### [AC-17] Kernel guidance
- **Given** the deployed `adaptive-dev` skill, references and role files
- **When** a bundle guidance test reads them
- **Then** they state: extension resolution at start (`extensions show`, `entry.read`, `entry.routes`); the assignment
  brief recorded with `boundary snapshot` and cleared with `boundary clear`; hub-only roles returning `needs_input`;
  the task tier (`boundary audit`, `plan --tier task` checks, rules check on changed documents); the batch tier in
  its order (complete verification and batch checks, one `reviewer` pass, the `documenter` step from
  `plan --tier batch`, the current-context update, document checks and `context check`); green landing with the
  user-authorized base-failure exception; named gates on demand; the current-context headings and `Source:` line; and
  each kernel role file names its generic base subagent and tells the child to read the extension overlays the brief
  lists after it

### [AC-18] Kernel text boundary
- **Given** every kernel asset of the `adaptive-dev` bundle
- **When** the kernel-asset test scans them
- **Then** none names a domain bundle (g-producer, g-foundation, the fixture domain bundle) or a domain tool

### [AC-19] Consumer fixture coverage
- **Given** a fixture domain bundle under `packages/devkit-adaptive/tests/` built from the g-producer target extension
  with domain commands stubbed
- **When** the installed-consumer e2e test runs against real wheels in a project selecting `adaptive-dev` and the
  fixture bundle
- **Then** every kernel command group runs against the fixture, and a test derived from the schema fields and the
  command registry fails when a schema 1 field or a command is not exercised

### [AC-20] Living Spec and wiring
- **Given** the change is complete
- **When** `devkit rules check`, `devkit sync --check` and the repository's complete verification run
- **Then** they pass with `CAP-DLV-adaptive-development` rewritten, CAP-DLV-adaptive-kernel, DESIGN-adaptive-extension-schema
  and UC-extend-adaptive-development active, `CAP-DLV-adaptive-assignments`, `OPS-assignment-attention-routing` and
  `UC-import-third-party-agent-assets` retired, every citation of a replaced rule ID repaired, and every `ADAPTIVE_*`
  code in source documented

## 5. Assumptions

1. Kernel role bases (Development choice inside D4 of `PLAN-adaptive-orchestration-kernel`): `planner` and `clarifier`
   on `role-worker`, `implementer` and `documenter` on `implementer`, `reviewer` on `reviewer`; the role files are
   bundle role files (`CAP-DIST-agent-projections#bundle-role-files`) deployed at
   `.devkit/managed/adaptive-dev/roles/<role>.md`.
2. A check's `argv` element that starts with `bundle:` is a bundle-source-relative path the resolver maps; every other
   element passes unchanged. Project-config entries are project-relative and accept no `bundle:` element.
3. The changed paths that are themselves indexed documents or the current-context record are never listed as
   uncovered by the batch plan: the document step reviews them as documents.
4. `--bundle` mode reads only the named bundle source: no receipt, no project configuration and no other bundle.
5. Boundary records live at `<git-common-dir>/devkit-adaptive/boundary/<task>.json` and plan inputs at
   `<git-common-dir>/devkit-adaptive/plan/<task ID or batch-<base>>.changed`; neither is tracked.
6. The release manifests are not changed: the release procedure records bundle fingerprints and versions.
