---
id: PROP-unify-development-installation
title: Ship SDD and Adaptive in one optional development package and bundle
summary: Offer both development approaches together or neither. Preserve project defaults, explicit task selection and active work across the upgrade.
status: reviewing                         # draft | reviewing | accepted
created_at: 2026-12-22
target_area: delivery/
priority: high                        # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: high                      # low | medium | high (hint for Development)
milestone: MS-unified-development
boundaries:
  owns:
    - delivery/
    - distribution/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-unify-development-installation] Ship SDD and Adaptive in one optional development package and bundle

## 1. Background & Hypothesis

A team that normally works in Adaptive should be able to start a formal change with `/spec`
without revisiting installation. A team using SDD should have the same freedom to use
`/adaptive-dev` for a separate experiment.

Today the two manifests select different defaults. The spec bundle opts in automatically
(`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml:1-5`).
Adaptive requires separate selection (`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/bundle.toml:1-6`,
`guides/INSTALL_GUIDE.md:115`). Task choice already has a separate owner
(`CAP-DIST-sync-and-transactions`, “Explicit task choice”).

We expect one optional distribution and one bundle to eliminate partial setups and duplicate
setup instructions while keeping the cost of each task's context specific to its approach.

## 2. Technical Spike Questions

- Which package entry points, release pins, document providers and downstream dependencies must
  move together so that a clean consumer discovers each command and provider exactly once?
- How should the upgrade map legacy receipt paths, overrides and conflicting opt-outs?
  Demonstrate a reversible upgrade with a locally modified role and overlapping role names.
- Which guidance must always be visible to route a request? Verify that loading the other
  approach's skills does not activate its lifecycle rules or consume its full context.

## 3. Proposed Design & Impact

### Installation and task choice

Ship `devkit-development` with one `development` bundle in the next release adopting this change.
Retire standalone releases of `devkit-spec` and `devkit-adaptive` for that line. Keep the document
system and harness usable independently. Provide no preset that exposes only one approach.

Keep `devkit spec`, `devkit adaptive`, `/spec`, `/adaptive-dev` and `/steer`. Let one short
guidance fragment direct new requests to `devkit config task-approach`. Keep the resolver in
devkit-dist. Load the selected approach's detailed guidance on demand.

| Project default | Ordinary request | New `/spec` | New `/adaptive-dev` |
| --- | --- | --- | --- |
| `sdd` or unset | SDD | SDD | Adaptive |
| `adaptive-dev` | Adaptive | SDD | Adaptive |

Resume with the original task evidence even after a default change. Keep SDD approvals,
records and workflow checks scoped to SDD work. Retain Adaptive context and verification
without creating SDD records. Preserve independent project checks and checks on explicitly
bound SDD artifacts.

Limit this change to packaging, routing guidance and asset ownership. Installation must work
with the project's existing records. Backlog pickup, workspace formats and resume semantics
can evolve independently of the package change.

### Upgrade and removal

| Starting state | Expected result |
| --- | --- |
| Neither installed | Keep development absent and unrelated commands usable. |
| SDD only or Adaptive only | Replace the old dependency with the shared distribution and expose both entries on adoption. |
| Both installed | Consolidate registrations and managed assets under one owner. |
| Explicit opt-outs, conflicting overrides or mixed releases | Show the affected choices and recovery steps before writing. Never silently undo an opt-out. |

Preview dependency, selection and managed path changes. Preserve defaults, task evidence,
active Units, user documents and local overrides. Removing development withdraws both entries
together. Leave project-owned workspaces under `specs/` and the `.devkit/adaptive-dev.md`
checkpoint intact through upgrade, removal and rollback whenever present. Document how to
restore the previous dependency lock, selection and managed assets if verification fails.

## 4. Lifecycle & Retirement Criteria

Before release, exercise the upgrade cases in isolated consumers and repeat sync to confirm
stability. Run the routing table and resume one task of each kind across a default change.
Verify that removal leaves unrelated capabilities working and that reinstallation recovers
the retained work. Include a failed migration and restoration of the prior state.

Replace standalone installation examples and tests with paired installation, absence and
legacy upgrade coverage. Retain tests for each approach's behavior. Exclude automatic
conversion of active work, changes to the default and rewrites of historical releases.
