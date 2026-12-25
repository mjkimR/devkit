---
id: ADR-generic-subagents-in-docs-bundle
title: Generic development subagents in the docs bundle with role-file overlays
summary: For subagents every development workflow needs, we ship generic tool variants in the docs bundle, specialized by bundle-owned role files, to reuse them without spec context, accepting role-worker loss in devkit-dist-only projects and an override migration.
proposal: SPEC-generic-subagents
supersedes: [ADR-role-worker-subagent]
status: accepted
created_at: 2026-12-07
---

# [ADR-generic-subagents-in-docs-bundle] Generic development subagents in the docs bundle with role-file overlays

Superseded in part by `ADR-paired-development-installation`: the direct bundle role directory requirement for the five Adaptive kernel overlays only. Generic limits, role fields and skill-local placement remain.

Superseded in part by `ADR-essential-delegation-package`: the clause that the `docs` bundle's `core` preset ships the
generic subagents and the rejection of a new package; its role-file overlay, fixed limits and the `devkit` bundle's
exclusion of subagents remain.

Superseded in part by `ADR-orchestrate-fewer-limits`: the clause "A caller that cannot find a generic subagent stops that delegation and reports the missing subagent and its cause" for `orchestrate` and the product review it coordinates only.

## 1. Context & Problem Statement

Research, critique and implementation subagents are needed in any development work, yet `scout`, `challenger`,
`implementer` and the spec reviewers each start with `devkit get-context spec` and return spec envelopes.
`ADR-role-worker-subagent` placed the one neutral subagent, `role-worker`, in the devkit-dist `devkit` bundle so that it
arrives wherever devkit-dist syncs. devkit-dist alone serves distribution without devkit development, and development
always installs devkit-docs, whose `docs` bundle is auto-selected (`MAT-subagent-move-evidence` §2).

## 2. Decision Drivers

- Any development workflow can spawn research, critique and implementation without loading spec context.
- A subagent file exists only where its host tool permissions differ; behavior extends without a new subagent.
- The distribution layer carries no development assets.
- Availability needs no new bundle dependency mechanism.

## 3. Considered Options

- Keep the spec-specific subagents and `role-worker` in the `devkit` bundle: no change, but non-spec workflows cannot
  reuse the roles and the distribution bundle keeps a development asset.
- Generic tool variants in the `docs` bundle, specialized by role files the owning bundle ships and the caller names
  at spawn: one file per permission set; spec, docs and catalog keep their procedures.
- Generic subagents in a new development bundle or package: a clean layer, but a new package or bundle for four
  files, against the decision to add no package.

## 4. Decision Outcome

The choice is generic tool variants in the `docs` bundle with role-file overlays, because the `docs` bundle is present
in every development installation and a role file reuses the procedure `role-worker` already follows.

- The `docs` bundle's `core` preset ships the generic subagents `role-worker`, `scout`, `reviewer`
  and `implementer`; they differ only in their host tool blocks. All four spec reviewers (`challenger`,
  `code-reviewer`, `reconcile-reviewer`, `ux-reviewer`) become role files on `reviewer`. → `CAP-DIST-agent-projections`, `CAP-DOCS-docs-bundle`
- Each generic subagent reads the role file its prompt names first and follows it as the assignment contract; without
  one, the prompt is the assignment. A role file and the payload narrow boundaries and set return fields; neither
  widens the host tool block or the subagent's fixed limits. → `CAP-DIST-agent-projections`
- A bundle that specializes a generic subagent ships its role files as managed files under
  `.devkit/managed/<bundle>/roles/`; skill-local roles stay in their skill's `roles/` directory.
  → `CAP-DIST-agent-projections`, `CAP-DLV-delivery-roles`
- The `devkit` bundle holds distribution guidance only and ships no subagent. → `CAP-DIST-content-packages`,
  `ARCH-04-1-ecosystem-boundaries`
- A caller that cannot find a generic subagent stops that delegation and reports the missing subagent and its cause.
  → `CAP-DLV-deep-research`, `CAP-DLV-uiux-improvement`, `CAP-DLV-design-exploration`

Supersedes in part `ADR-role-worker-subagent`: the clauses that the `devkit` bundle's `core` preset ships
`role-worker` and that the `devkit` bundle holds general subagents other bundles share.

## 5. Consequences

- A project with devkit-dist alone, or with `docs = false`, has no `role-worker`; catalog skills there stop their
  delegation and report the cause.
- Managed paths and per-role model identities move to the generic subagent that carries each role
  (`devkit:role-worker` to `docs:role-worker`, `spec:scout` to `docs:scout`, `spec:implementer` to
  `docs:implementer`, and `spec:challenger`, `spec:code-reviewer`, `spec:reconcile-reviewer` and `spec:ux-reviewer`
  to `docs:reviewer`); roles on one generic subagent share
  its model level. An override splits: its procedure moves to `.devkit/overrides/<bundle>/roles/<role>.md` and its
  host settings to `.devkit/overrides/docs/subagents/<generic>.md`. Release notes name both mappings, and an edited
  managed copy is reported as an orphan.
- On Codex, which has no tool allowlist, the `implementer` no-delegation limit rests on its contract text.
- `reviewer` carries the `code-reviewer` host settings: no Codex `sandbox_mode`, and on Claude Code Read, Grep, Glob
  and Bash with Write and Edit disallowed. Codex documentation states that a subagent inherits the parent session's
  sandbox and that an agent file's `sandbox_mode` does not override it, so the folded read-only roles lose no
  Codex-enforced guarantee (checked against documentation, not a live Codex run). Bash can still write on Claude
  Code unless `permissions.deny` blocks it; the write guard stays the caller's before/after snapshot comparison,
  which misses ignored paths, as today.
- The docs additions and the spec and devkit removals land in one change: two selected bundles shipping one subagent
  name fail sync with `BUNDLE_CONFLICT`.
- Envelope kinds (`scout`, `challenger`, `review`, `reconcile-check`, `ux-review`) do not change.

## 6. Confirmation

- A docs bundle integration test asserts the generic subagents' projections for all three hosts with their statuses
  and Claude Code tool lists; the devkit bundle test asserts it ships no subagent.
- Spec bundle tests assert its role files, their named subagent types and that workflow stage roles resolve to them.
- A sync test moves a subagent between bundles in one sync and asserts the old managed file is removed.
