---
id: ADR-adaptive-extension-points
title: Extend the adaptive kernel through a declared extension file
summary: For domain bundles customizing adaptive development, we resolve a schema-versioned extension file shipped as a document asset for roles, tier checks, gates, document inputs and routes, to extend without editing kernel text, accepting a published schema.
proposal: SPEC-adaptive-orchestration-kernel
status: accepted
created_at: 2026-12-10
---

# [ADR-adaptive-extension-points] Extend the adaptive kernel through a declared extension file

Superseded in part by `ADR-adaptive-host-discretion`: the statement in the worked example that the Host dispatches a domain subagent "under the same hub-only rule as a kernel role" only.

## 1. Context & Problem Statement

Customization is a primary goal of the kernel: a domain bundle must plug in its own roles or overlays of kernel roles,
domain checks in the verification tiers, evidence tools (named by its own overlays), document-sync inputs and routing without forking or
overriding kernel text. Today g-producer carries orchestration and domain text in one skill at its 12 KiB budget
(16 commits, open feedback `producer-skill-budget-exhausted`), and nothing it declares can be checked mechanically.
The bundle manifest has no bundle-to-bundle dependency (`CAP-DIST-manifest-spec`).

## 2. Decision Drivers

- A domain bundle changes no kernel file and needs no `devkit override` of kernel assets; a project may still override or disable domain entries.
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

Chosen: the declared extension file, because it is checkable and needs no devkit-dist contract change.

- A domain bundle declares its extension in `adaptive/extension.toml` as a `document` asset, read through the
  installation receipt's deployed asset path so a project override takes effect; the project adds entries and a
  `disable` list under `[tool.devkit-adaptive]` in `.devkit/config.toml`.
  → `CAP-DLV-adaptive-kernel#extension-discovery` (MUST).
- Schema 1 extension points are `roles` (a domain role on the bundle's own subagent, or an overlay extending a kernel
  role), `checks.task`, `checks.batch`, `gates`, `boundary.hub_only`, `docs.ignore`, `entry.read`, `entry.routes` and
  `current_context.headings`; every check receives the base commit and the changed-path list. Their datasheet is
  `DESIGN-adaptive-extension-schema`.
- Extensions merge by bundle name, then file order, then project config; a duplicate role ID, check ID or route
  condition is an error, never an override. → `CAP-DLV-adaptive-kernel#extension-conflicts` (MUST).
- The entry resolves extensions at start, reads their `entry.read` documents and follows matching routes.
  → `CAP-DLV-adaptive-development#extension-use` (MUST).
- Kernel assets name no domain bundle; customization goes only through the extension file and the domain bundle's own
  assets. → `CAP-DLV-adaptive-development#kernel-text-boundary` (MUST).
- `devkit adaptive extensions check` and `devkit adaptive plan --format json`, both able to read an unsynced bundle
  source, make an extension testable by snapshot in the domain bundle's repository.
  → `CAP-DLV-adaptive-kernel#unsynced-bundle-input` (MUST).
- An extension overlay is a bundle role file that the kernel overlay tells the child to read after itself, and it may
  only narrow authority. → `CAP-DLV-adaptive-development#kernel-roles` (MUST).
- Path-to-document ownership stays with frontmatter `entrypoints`; schema 1 has no path-owner mapping and no evidence
  tool list.

Worked example (g-producer; key names are illustrative, `DESIGN-adaptive-extension-schema` fixes them):

- **Add a domain subagent role** (`play-critic`). The bundle ships the role contract as an ordinary `subagent` asset
  in its `bundle.toml` (`source = "subagents/play-critic.md"`, `CAP-DIST-manifest-spec`), which sync projects per
  agent like any subagent, and one entry in `adaptive/extension.toml`: `[[roles]]` with `id = "play-critic"` and
  `subagent = "play-critic"`, named by the `playtest` gate (`[gates.playtest]` with `roles = ["play-critic"]`). The
  kernel reads only the extension: `extensions show` lists the role, `plan --tier gate:playtest` names it, and the
  Host dispatches that subagent under the same hub-only rule as a kernel role.
- **Overlay a kernel role** (Godot rules for `implementer`). The bundle ships a bundle role file
  `roles/godot-implementer.md` (`CAP-DIST-agent-projections` rule 5: a managed document whose frontmatter names `role`
  and the generic `subagent`) and a `[[roles]]` entry with `id = "godot-implementer"`, `extends = "implementer"` and
  `file = "roles/godot-implementer.md"`. For every `implementer` task the Host names the kernel overlay as the role
  file and lists `godot-implementer` in the brief; the child reads it after the kernel overlay, and it may only
  narrow authority.
- **Enable or disable.** The user selects the domain bundle beside `adaptive-dev` and runs `devkit sync`; every role
  in its extension is then active with no further step. `disable = ["play-critic"]` under `[tool.devkit-adaptive]` in
  `.devkit/config.toml` turns one entry off (an ID naming no entry fails `extensions check`), the same table adds
  project entries, `devkit override` of the extension or role file changes it in place, and deselecting the bundle
  removes all of its entries.
- **Verify.** The bundle author runs `devkit adaptive extensions check --bundle <source dir>` and snapshots
  `devkit adaptive plan --bundle <source dir> --format json` in the bundle's own tests; no kernel file changes.

## 5. Consequences

- Positive: g-producer moves its domain text into its own documents; extensions are pinned by snapshot tests.
- Negative: schema 1 is a published contract for domain bundles; a change needs a new schema version.
- Follow-up: a manifest asset kind for extensions when a second kernel-like bundle needs build-time validation.

## 6. Confirmation

Kernel tests over the fixture domain bundle (every extension point used); `devkit adaptive extensions check` in the
domain bundle's own tests.
