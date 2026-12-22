---
id: PROP-unify-development-installation-target
title: Target Living Spec Structure for PROP-unify-development-installation
status: draft
proposal: PROP-unify-development-installation
created_at: 2026-12-22
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
  - file: docs/usecases/delivery/UC-extend-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
  - file: docs/architecture/ARCH-01-introduction-and-goals.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/architecture/ARCH-05-3-command-plugins.md
  - file: docs/development/reference/adaptive.md
  - file: docs/development/reference/spec.md
  - file: docs/development/reference/distribution.md
---

# [Blueprint] PROP-unify-development-installation — Unified development installation

## 1. System Capabilities Plan

In `CAP-DLV-adaptive-development`:

- **Paired installation**. Replaces **Independent installation**. WHEN a consumer installs
  `devkit-development`, the distribution MUST provide both command groups with their document
  and harness dependencies.
- **Shared bundle selection**. Replaces **Kernel selection**. WHEN a project selects
  `development`, sync MUST deploy both approaches' entry skills, their supporting assets and
  one routing pointer without changing the project default or creating task records.
  Retain the Adaptive role set, current-context template and exclusions from generated content.
  Specify the new role locations after checking name collisions.
- **Development bundle name**. Replaces **One name**. WHEN a project selects the shared
  bundle, the selection MUST use `development`. Retain `adaptive-dev` for the approach, entry
  skill and checkpoint basename, `devkit adaptive` for commands and “adaptive development”
  for prose. Preserve the rejection of `incubation` identifiers and legacy file fallback.
  Distinguish migration of old selections from new selection and task routing.

In `CAP-DIST-sync-and-transactions`:

- **Development removal**. WHEN a project deselects development, sync MUST withdraw both
  approaches' managed entries together while preserving user-owned work.
- **Legacy selection conflicts**. IF migration cannot preserve a selection or local override
  unambiguously, the upgrade MUST report the conflict before changing project files.

Exercise these rules with clean, upgraded and removed installations. Verify that migration,
removal and rollback preserve existing `specs/` contents and `.devkit/adaptive-dev.md` without
requiring either to exist. Keep the existing task choice contract.
Update provider ownership and evidence paths in `CAP-DLV-project-policy`,
`CAP-DLV-proposal-planning` and `CAP-DLV-spec-bundles`. Preserve policy, active-work and blocker
semantics. Inventory remaining package references during Planning.

## 2. Use Cases Plan

In `UC-extend-adaptive-development` and `UC-advance-an-idea`, start from the shared installation.
Show how an SDD-default project starts Adaptive work and how an Adaptive-default project starts
formal work. Check that the next ordinary request still follows the original default.

## 3. Architecture & Decision Impact

Update `ARCH-01-introduction-and-goals`, `ARCH-05-1-containers`, `ARCH-05-2-components` and
`ARCH-05-3-command-plugins` for one optional provider with separate lifecycle implementations.
During Planning, prepare a replacement decision for `ADR-adaptive-dev-distribution` and the
affected bundle naming clauses of `ADR-adaptive-development-and-research` and
`ADR-adaptive-kernel-recast`. Preserve unrelated clauses. Verify a clean selection and an
upgrade from `adaptive-dev` separately from task selection under both defaults.

## 4. Development Conventions & Governance

Align the distribution, spec and adaptive references with a single installation and recovery
procedure. Update the installation guide, package READMEs, release inventory and repository
configuration in the same delivery. Retain approach-specific command examples and checks.

## 5. System Before & After Comparison

Independent package and bundle choices become one optional installation and one selection.
Projects keep their current approach settings. The two command groups and lifecycle contracts
remain independently testable within the shared distribution.
