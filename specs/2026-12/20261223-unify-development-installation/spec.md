---
id: SPEC-unify-development-installation
title: Ship SDD and Adaptive in one optional development package and bundle
summary: Offer both development approaches together or neither. Preserve project defaults, explicit task selection and active work across the upgrade.
status: planned
created: 2026-12-23
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-unify-development-installation] Ship SDD and Adaptive in one optional development package and bundle

## 1. Problem Statement & Motivation

Handed off from proposal PROP-unify-development-installation on 2026-12-23.
- **Preserved Materials**: `docs/materials/2026-12/20261223-unify-development-installation`
- Target Docs Blueprint: `PROP-unify-development-installation-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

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

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Ship SDD and Adaptive in one optional development package and bundle so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- Which package entry points, release pins, document providers and downstream dependencies must
  move together so that a clean consumer discovers each command and provider exactly once?
- How should the upgrade map legacy receipt paths, overrides and conflicting opt-outs?
  Demonstrate a reversible upgrade with a locally modified role and overlapping role names.
- Which guidance must always be visible to route a request? Verify that loading the other
  approach's skills does not activate its lifecycle rules or consume its full context.

### 3. Proposed Design & Impact

#### Installation and task choice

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

#### Upgrade and removal

| Starting state | Expected result |
| --- | --- |
| Neither installed | Keep development absent and unrelated commands usable. |
| SDD only or Adaptive only | Replace the old dependency with the shared distribution and expose both entries on adoption. |
| Both installed | Consolidate registrations and managed assets under one owner. |
| Explicit opt-outs, conflicting overrides or mixed releases | Show the affected choices and recovery steps before writing. Never silently undo an opt-out. |

Preview dependency, selection and managed path changes. Preserve defaults, task evidence,
active Units, user documents and local overrides. Deselecting development withdraws receipt ownership of both entries together.
Sync removes unchanged files. An edited projection can survive as an orphan. Leave project-owned workspaces under `specs/` and the `.devkit/adaptive-dev.md`
checkpoint intact through upgrade, removal and rollback whenever present. Document how to
restore the previous dependency lock, selection and managed assets if verification fails.

#### Planning decisions

- Put both regular import packages in `packages/devkit-development/src/`. Keep the existing
  command targets and SDD extension keys. Retain the `devkit-spec` version display label using
  the installed `devkit-development` version. Combine exact internal requirements and preserve
  the search extra. Keep the module dependency graph disjoint above shared libraries.
- Register only `development = "devkit_spec.bundles.development"` in `devkit.bundles`.
  Use explicit `devkit add development` for adoption. Neither implicit discovery nor an inherited
  workflow default opts a project in. Both `core` and reserved `all` deploy the complete pair.
  Deselecting removes both sets of managed assets. Uninstall the wheel too for a runtime
  without the commands or installed providers. Retain any independently wanted dependencies.
- Keep the common constitution short. One guidance line within 300 bytes covers resolution,
  original evidence on resume and missing prerequisites. `get-context development` loads
  only the common guidance. After resolution, read the selected managed document
  `context/sdd.md` or `context/adaptive-dev.md` under `.devkit/managed/development/`,
  once per agent context and after context loss, including roles. Direct entry, playbook,
  ordinary intake and worker instructions point to the same routing sequence. Keep the SDD
  discovery step and its exceptions. Loading another entry for inspection grants no authority.
- Use `roles/` for the SDD role files and `adaptive/roles/` for the Adaptive overlays,
  with document asset IDs `roles` and `adaptive-roles`. Keep SDD templates in `templates/`
  and the Adaptive template in `adaptive/templates/`. Update extension lookup, native role
  references, template reads, playbook IDs and qualifications together. Preserve unqualified
  skill names, workflow IDs, config tables, scratch paths and branch evidence.
- The two former packages leave the next release inventory. Preserve old release sets,
  update the current lock, installation recipes and selected repository assets together.
  Carry forward all features on the delivery base. Recheck the path inventory after the
  other milestone work lands. This change adds no workspace or decision-record behavior.

#### Reversible adoption

Use a documented, tested sequence of existing package manager and sync operations. The preview
is a rehearsal on an isolated copy with the same configuration, receipt, overrides, managed
and projected state. Keep a restorable snapshot of those inputs, dependency declarations,
source pins and lock, including ignored local files and modes. Keep the old runtime available.
Do not copy secrets into reports. Keep work quiescent for application and recheck the input
diff before replay. Stop and re-preview if anything changed.

1. Compare installed metadata, requested presets including explicit false entries, role-level
   settings, receipt, overrides and drift. Show the dependency and path diff, proposed selection,
   conflicts and remedy before touching the live checkout. Require a coherent old or new runtime.
   Replace a mixed environment from a known lock in a clean environment. Never overlay wheels
   owning the same import paths. Reject ambiguous target files, unsupported presets, edited
   managed files, unsafe paths, pending transactions and unresolved drift. Keep both disabled
   if opted out unless the project explicitly resolves the conflict in favor of both. Rehearse
   no changes for absence. An installed but unselected workflow stays unselected until adoption.
   Before replay, compare every project workflow stage's effective role, generic subagent,
   contract and skill before and after the rehearsal, including local shadows. The workflow
   engine discovers only direct children of the bundle's `roles/` directory. An Adaptive-only
   project stage named `implementer` could switch to the SDD contract and `planner` could
   disappear. Stop on missing, changed or shadowed bindings. Require an explicit mapping
   verified by workflow validation and stage evidence. For example, assign a distinct
   project-local role in `[workflow] roles_dir` and update that project's stage to refer
   to it. Preserve the Adaptive contract and generic limits without shadowing SDD stages.
   Include these project edits in both the preview and rollback snapshot. If active work
   cannot retain its contract, keep the old setup until the mapping is resolved.
2. For an adopting project use the old runtime to remove each deployed legacy bundle, keeping
   original overrides and baselines. Replace requirements and re-lock as one dependency change.
   Retire obsolete selection keys after reconciling opt-outs. Re-key any bundle-qualified
   model settings and playbook references. Select the pair with the new runtime. Start each
   affected asset from its new upstream via `devkit override create`, merge the reviewed local
   delta against the old baseline and sync again. Preserve original bytes for rollback.
   Resolve missing baselines, incompatible edits, collisions and two-to-one pointer changes
   explicitly in rehearsal. Never infer a winner or silently accept upstream drift.
3. Compare the preview with the intended outcome, including retained overrides and untouched
   work. Apply only after conflicts are resolved. Each sync uses its normal lock, journal,
   ownership and recovery checks. Package replacement and successive syncs have separate
   commit points. On interruption use the matching runtime's recovery first. On failed
   verification restore the captured inputs and outputs including originally absent paths,
   restore the old environment from its lock and confirm the original status and file digests.
   Stop on intervening edits before restoration. Never remove foreign files or alter active work.

### 4. Lifecycle & Retirement Criteria

Before release, exercise the upgrade cases in isolated consumers and repeat sync to confirm
stability. Run the routing table and resume one task of each kind across a default change.
Test an Adaptive-only project workflow that binds both `implementer` and `planner`.
Verify the stop before a changed binding and the explicit mapping on retry. Test deselection
with one locally edited host projection. Report `ORPHAN_LEFT` and the surviving path,
preserve the edit for manual reconciliation, and verify host discovery after recovery before
claiming both entries are gone. Verify that removal leaves unrelated capabilities working and that reinstallation recovers
the retained work. Include a failed migration and restoration of the prior state.

Replace standalone installation examples and tests with paired installation, absence and
legacy upgrade coverage. Retain tests for each approach's behavior. Exclude automatic
conversion of active work, changes to the default and rewrites of historical releases.

