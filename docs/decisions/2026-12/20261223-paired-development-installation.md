---
id: ADR-paired-development-installation
title: Ship both development approaches in one optional wheel and bundle
summary: For teams choosing a workflow per task, we ship both approaches in one optional wheel and bundle to remove partial setups, accepting a coordinated upgrade and a larger install for single-approach consumers.
proposal: SPEC-unify-development-installation
supersedes: [ADR-adaptive-dev-distribution, ADR-adaptive-requires-document-system, ADR-adaptive-development-and-research, ADR-adaptive-kernel-recast, ADR-document-system, ADR-task-approach, ADR-package-ownership-and-release-version, ADR-active-work-overlay, ADR-blockers-overlay, ADR-rule-markers, ADR-opt-in-contract-links, ADR-orchestration-workers, ADR-proposal-acceptance, ADR-local-and-pull-request-integration, ADR-retire-native-approval-and-moved-ownership-clauses, ADR-generic-subagents-in-docs-bundle]
status: accepted
created_at: 2026-12-22
---

# [ADR-paired-development-installation] Ship both development approaches in one optional wheel and bundle

## 1. Context & Problem Statement

A project can select a task its installed assets cannot start. Two distribution registrations,
preset policies and routing fragments also require the same installation choice to be maintained
in several places. Both approaches already use the document system. The task resolver works
without either. The primary compatibility risk is losing local overrides and active work when
the old package owners disappear.

## 2. Decision Drivers

- Enable either entry without another dependency change.
- Keep document-only and harness-only environments small.
- Preserve workflow authority, installed path ownership and local recovery.
- Minimize recurring release and routing work without changing public import names.

## 3. Considered Options

- Keep independent packages and document a combined install. Partial selection and separate
  release identities survive.
- Add a metapackage. It lowers adoption cost but preserves both old wheels, pointers and
  independent selections.
- **One optional wheel with a paired preset (selected)**. Move assets and update consumers
  together once. Single-workflow consumers take a larger install.
- Collapse the Python packages too. This adds import churn without removing another
  installation choice.

## 4. Decision Outcome

Use one optional distribution and one explicit bundle selection. This keeps the task choice
available to both workflows and avoids automatically deploying newly paired assets to a
project with a legacy opt-out.

- `devkit-development` alone owns `devkit_spec` and `devkit_adaptive`, mounts both commands,
  pins the document and harness layers and retains the SDD providers. → `CAP-DLV-adaptive-development` the **Paired installation** draft (MUST).
- Both workflows ship through the same selection. → `CAP-DLV-adaptive-development` the **Shared bundle selection** draft (MUST).
- The bundle name is independent of task and checkpoint names. → `CAP-DLV-adaptive-development` the **Development bundle name** draft (MUST).
- The shared pointer routes to the existing task resolver. → `CAP-HARN-agent-guidance` the **Common routing pointer** draft (MUST).
- Adoption stops before any ambiguous live change. → `CAP-DIST-sync-and-transactions` the **Legacy selection conflicts** draft (MUST).

- The five Adaptive overlays resolve outside the workflow role directory so that both
  implementer contracts can coexist. → `CAP-DIST-agent-projections` the **Kernel overlay location** draft (MUST).

Supersedes in part `ADR-generic-subagents-in-docs-bundle`: the direct bundle role directory requirement for the five Adaptive kernel overlays only. Generic limits, role fields and skill-local placement remain.

Supersedes in part `ADR-adaptive-dev-distribution`: the dedicated wheel, registration, bundle name, asset location, independent installation, unchanged-version assumption for this move and fresh-install-only transition. Catalog independence and runtime exclusions remain.

Supersedes in part `ADR-adaptive-requires-document-system`: the standalone Adaptive requirement and installation free of the SDD implementation. Exact document pins, one-way imports, document access and lifecycle isolation remain.

Supersedes in part `ADR-adaptive-development-and-research`: the Adaptive bundle identifier, separate selection, independent installation, spec:core baseline ownership and instructions to add the SDD package for adoption. Task names, checkpoint ownership, baseline evidence and independent research remain.

Supersedes in part `ADR-adaptive-kernel-recast`: the kernel bundle identity, preset contents, separate pointer and prohibition of subagents in the entire preset. The Adaptive component still contributes no subagent.

Supersedes in part `ADR-document-system`: the standalone SDD distribution, auto-selected spec bundle, separate pointer, context name, bundle-wide skill prefix, package prerequisite and provider registration owner. Command names, version label, generic-first layering and documents-only support remain.

Supersedes in part `ADR-task-approach`: package independence between the two delivery implementations at installation only. Resolution and policy inspection remain independent of both.

Supersedes in part `ADR-package-ownership-and-release-version`: the unchanged bundle IDs and the distribution responsible for the SDD harness pin and configuration contribution. The executable, extension groups and unique installed-path ownership remain.

Supersedes in part `ADR-active-work-overlay`: the distribution registering the active-work provider only.

Supersedes in part `ADR-blockers-overlay`: the distribution registering the blockers provider only.

Supersedes in part `ADR-rule-markers`: the distribution registering the planned-rule hygiene provider only.

Supersedes in part `ADR-opt-in-contract-links`: the SDD bundle and hygiene provider distribution names only.

Supersedes in part `ADR-orchestration-workers`: the spec package attribution for attachment checks and the managed Planning reference prefix only.

Supersedes in part `ADR-proposal-acceptance`: the owning bundle for the proposal boundary rule only.

Supersedes in part `ADR-local-and-pull-request-integration`: the distribution supplying SDD integration readiness only.

Supersedes in part `ADR-retire-native-approval-and-moved-ownership-clauses`: the retained lifecycle template owner and role context source names only. Document templates and steering discovery stay in docs.

## 5. Consequences

One version now carries fixes to either approach. No catalog dependency, compatibility
wheel, second command registration, runtime scheduler or lifecycle bridge is needed.
Existing projects rehearse migration before changing environments. Removing selected
assets alone leaves installed Python extensions available. Switching approaches for a new
task requires no package action. Existing work retains its original requirements.

## 6. Confirmation

Inspect wheel metadata and ownership in an isolated consumer. Exercise paired and absent
installs, both former single installs, conflicts, restoration, repeated sync, role resolution
and task continuation. Verify package direction with `RULE-architecture` and exercise
document lookup, hygiene, worktree attachment and integration against the new provider.
