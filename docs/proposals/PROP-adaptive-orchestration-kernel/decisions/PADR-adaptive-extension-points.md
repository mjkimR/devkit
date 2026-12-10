---
id: PADR-adaptive-extension-points
title: Extend the adaptive kernel through a declared extension file
summary: For domain bundles customizing adaptive development, we resolve a schema-versioned extension file shipped as a document asset for roles, tier checks, gates, evidence tools, document inputs and routes, to extend without editing kernel text, accepting a published schema.
proposal: PROP-adaptive-orchestration-kernel
status: draft
created_at: 2026-12-10
---

# [PADR-adaptive-extension-points] Extend the adaptive kernel through a declared extension file

## 1. Context & Problem Statement

Customization is a primary goal of the kernel: a domain bundle must plug in its own roles or overlays of kernel roles,
domain checks in the verification tiers, evidence tools, document-sync inputs and routing without forking or
overriding kernel text. Today g-producer carries orchestration and domain text in one skill at its 12 KiB budget
(16 commits, open feedback `producer-skill-budget-exhausted`), and nothing it declares can be checked mechanically.
The bundle manifest has no bundle-to-bundle dependency (`CAP-DIST-manifest-spec`).

## 2. Decision Drivers

- A domain bundle changes no kernel file and is never overridden by `devkit override`.
- An extension is testable in the domain bundle's own repository without running an agent.
- No new manifest asset kind or devkit-dist change unless a second consumer needs it.
- Readable by agents and humans; declarative over code.

## 3. Considered Options

- A schema-versioned `adaptive/extension.toml` shipped as a `document` asset, resolved and checked by kernel commands
  (selected).
- A new manifest asset kind validated by `devkit bundle validate`: validation at build time, but a devkit-dist
  contract change for one consumer.
- Python entry-point plugins: most expressive, but domain bundles need code and agents cannot read the extension.
- Prose convention only (today): untestable and keeps the budget pressure.

## 4. Decision Outcome

Chosen: the declared extension file, because it is checkable and needs no change outside devkit-adaptive.

- A domain bundle declares its extension in `adaptive/extension.toml` as a `document` asset; the project adds entries
  under `[adaptive]` in `.devkit/config.toml`. → CAP-DLV-adaptive-kernel (planned).
- Schema 1 extension points are `roles`, `checks.task`, `checks.batch`, `gates`, `evidence`, `boundary.hub_only`,
  `docs.path_owners`, `docs.ignore`, `entry.read`, `entry.routes` and `current_context.headings`; their datasheet is
  DESIGN-adaptive-extension-schema (planned).
- Extensions merge in bundle selection order, then project config; a duplicate role ID, check ID or route condition
  is an error, never an override. → CAP-DLV-adaptive-kernel (planned).
- The entry resolves extensions at start, reads their `entry.read` documents and follows matching routes.
  → `CAP-DLV-adaptive-development` the **Extension use** draft (MUST).
- Kernel assets name no domain bundle; customization goes only through the extension file and the domain bundle's own
  assets. → `CAP-DLV-adaptive-development` the **Kernel text boundary** draft (MUST).
- `devkit adaptive extensions check` and `devkit adaptive plan --format json` make an extension testable by snapshot.
  → CAP-DLV-adaptive-kernel (planned).
- An extension role overlay may only narrow the authority of the kernel role it extends.
  → `CAP-DLV-adaptive-development` the **Kernel roles** draft (MUST).

## 5. Consequences

- Positive: g-producer moves its domain text into its own documents; extensions are pinned by snapshot tests.
- Negative: schema 1 is a published contract for domain bundles; a change needs a new schema version.
- Follow-up: a manifest asset kind for extensions when a second kernel-like bundle needs build-time validation.

## 6. Confirmation

Kernel tests over the fixture domain bundle (every extension point used); `devkit adaptive extensions check` in the
domain bundle's own tests.
