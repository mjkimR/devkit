---
id: SPEC-essential-package
title: Extract devkit-essential Subagents and Core Explicit Workflow Skills
summary: Extract generic subagents from devkit-docs into a zero-dependency devkit-essential package alongside unified orchestrate, code-sweep, decision-brief, review-triage, and polish-skill assets.
status: in-progress
created: 2026-12-11
related_capabilities: [CAP-DOCS-docs-bundle, CAP-DIST-agent-projections, CAP-DIST-content-packages, CAP-DLV-maintenance-sweep, CAP-HARN-agent-guidance, CAP-DLV-design-exploration, CAP-DLV-uiux-improvement]
related_usecases: [UC-run-a-maintenance-sweep, UC-keep-the-living-spec-consistent, UC-plan-and-hand-off-a-proposal, UC-extend-adaptive-development]
workflow: sdd-spec-feature
---

# [SPEC-essential-package] Extract devkit-essential Subagents and Core Explicit Workflow Skills

## 1. Problem Statement & Motivation

Handed off from proposal PROP-essential-package on 2026-12-11.

- **Preserved Materials**: `docs/materials/2026-12/20261211-essential-package`
- **Target Docs Blueprint**: `PROP-essential-package-target` (Living Spec targets for this plan and `reconcile.md`)
- **Decision**: `ADR-essential-delegation-package`

The five generic development subagents (`role-worker`, `scout`, `reviewer`, `implementer`, `moonshot`) and the
orchestration stance ship in the `docs` bundle of devkit-docs beside eleven Living Spec document rules and the
always-loaded `devkit-contract` pytest plugin (`CAP-DOCS-docs-bundle`). Content-only catalog skills that delegate to
`role-worker` (`design-explore`, `app-uiux-improve`, `deep-research`) and lightweight repositories that want generic
delegation without the document rules must install devkit-docs. The spec and adaptive workflows hardcode
`.devkit/managed/docs/skills/orchestration/SKILL.md` as their base stance
(`docs/materials/2026-12/20261211-essential-package/20261211-essential-package-evidence.md` §2).

High-value explicit skills (`orchestrate`, `decision-brief`, `code-sweep`, `review-triage`, `polish-skill`) live only
outside this repository, outside its authoring rules and tests, and `code-sweep` diverges from the catalog's
`maintenance` sweep playbook (`CAP-DLV-maintenance-sweep`). A caller sees only a subagent's `<title>. <description>`
before spawning it, so brief guidance placed anywhere else arrives too late or costs every child an `AGENTS.md` line.

**Hypothesis**: a zero-dependency devkit-essential wheel with an auto-selected `essential` bundle (default preset
`subagents`: the five generic subagents and an unprojected orchestration stance document; opt-in preset `skills`:
the five user-invoked skills), compact caller contracts in the subagent descriptions and a unified `code-sweep` skill
that retires the `maintenance` bundle decouples generic delegation from devkit-docs, removes the dual checklist
maintenance and gives `PROP-dist-global-scope` clean building blocks.

## 2. User Stories

- **US-1**: As a developer of a lightweight or catalog-only repository, I want the generic subagents without the
  document rules so that delegating skills work with a content-only install.
- **US-2**: As an existing devkit-docs, devkit-spec or devkit-adaptive consumer, I want one upgrade sync to move the
  generic subagents to the new bundle so that my delegation keeps working with no manual step beyond renamed role keys
  and override paths.
- **US-3**: As a user, I want `/orchestrate`, `/decision-brief`, `/code-sweep`, `/review-triage` and `/polish-skill`
  shipped and tested as devkit skills so that one source replaces the copies kept elsewhere.
- **US-4**: As a caller agent, I want each generic subagent's description to say when to select it and what its brief
  must carry so that I brief it correctly before spawning.
- **US-5**: As a maintainer, I want one `code-sweep` skill that finds, verifies, prioritizes and decides findings and
  leaves their application to me so that one checklist set is maintained.

## 3. Non-Goals

1. **Scope Excluded**: user-global (`$HOME`) asset installation, a default global scope for any preset and the
   per-asset `global_eligible` key. User-global installation of `essential:skills` is left to
   `PROP-dist-global-scope`'s explicit `devkit add --global` call; `PROP-dispatch-package` sets `global_eligible`.
2. **Scope Excluded**: `devkit-dispatch`, `devkit codex` and `orchestrate-codex` (`PROP-dispatch-package`), and
   removing the external setup-scripts copies of the five skills.
3. **Scope Excluded**: porting `polish-doc`, `research-req` or `research-review`, and any always-loaded `AGENTS.md`
   pointer, instruction asset or context document for the `essential` bundle.
4. **Scope Excluded**: a bundle retirement, alias, stub, deprecation notice or compatibility handling in devkit-dist
   for the removed `maintenance` bundle or the old `docs:<subagent>` role keys; no devkit-dist source change beyond
   the config template help text.
5. **Scope Excluded**: an application procedure for sweep findings inside `code-sweep` (an apply mode, applier
   subagents or routing to a development workflow).
6. **Scope Excluded**: a host-general-subagent fallback when a generic subagent is missing.

## 4. Acceptance Criteria & Behavioral Contracts

Checks establish packaging, projection and instruction text. They do not measure model obedience; routing and
grading instructions beyond their required phrases are review-only.

### [AC-01] Package and bundle registration

- **Given** the `devkit-essential` package
- **When** its bundle tests and the repository smoke inventory run
- **Then** its `pyproject.toml` declares `dependencies = []` and the entry point
  `essential = "devkit_essential.bundles.essential"`, the manifest version equals the package version, the bundle
  declares `auto_select = true`, `default_preset = "subagents"` and exactly the presets `subagents` and `skills`,
  `.devkit/architecture.toml` declares `devkit_essential` as a `content` package, and `tests/e2e/smoke.sh` asserts the
  `essential` bundle among the installed bundles.

### [AC-02] Default subagents preset

- **Given** a project with devkit-docs and devkit-essential installed and no `essential` selection
- **When** `devkit sync` runs for `claude-code`, `codex` and `antigravity`
- **Then** `role-worker`, `scout`, `reviewer`, `implementer` and `moonshot` are projected at their native paths with
  managed sources under `.devkit/managed/essential/subagents/`, `.devkit/managed/essential/orchestration.md` exists,
  no skill of the `essential` bundle is projected, the root `AGENTS.md` block names no `essential` context load or
  essential asset, the `docs` bundle deploys no subagent and no `orchestration` skill, and
  `.devkit/managed/docs/roles/doc-writer.md` is still deployed.

### [AC-03] Orchestration stance wording and scope

- **Given** the stance document source
- **When** its text is read
- **Then** it contains a `## Who orchestrates` section before a `## Stance` section; the scope section contains
  "If another agent started you", "follow your assignment and contract", "make you split and dispatch work" and
  "their limits bind over this stance"; the stance section contains "keep the plan and decisions", "delegate
  exploration, edits, tests, research and review to subagents", "launch independent tasks together", "conclusions,
  not file dumps", "as finely as disjoint write scopes allow", "never share a file to modify" and "wait for its
  result" (case-insensitive); and it names no workspace skill, no spec term (unit, wave, envelope) and no document ID.

### [AC-04] Caller contract in descriptions

- **Given** the five generic subagent contracts
- **When** their `description` fields are read
- **Then** each adds at most two sentences to its purpose sentence (at most three sentences in total), and they name
  the brief inputs: `implementer` an assigned write scope and a verification command, `role-worker` a role file's
  absolute path or a multi-step assignment, `scout` and `reviewer` a read scope and evidence criteria, `moonshot` no
  repository paths, code or rules.

### [AC-05] Role key and override migration

- **Given** a project with the `essential` bundle synced
- **When** `.devkit/config.toml` sets `[subagents.roles."essential:scout"]` or an override exists at
  `.devkit/overrides/essential/subagents/scout.md`
- **Then** the projected `scout` reflects the setting or the override; a remaining `[subagents.roles."docs:scout"]`
  key fails `devkit sync` with the existing unknown-role error and no alias; and the devkit-dist config template help
  text names `"essential:scout"` and no `"docs:scout"`.

### [AC-06] One-sync upgrade

- **Given** a project synchronized with a `docs` bundle that still ships the five generic subagents and the
  `orchestration` skill in `core`
- **When** the project syncs once with the current `docs` and `essential` bundles
- **Then** the sync completes without a conflict error, every projected subagent stays at its native path, and
  `.devkit/managed/docs/subagents/`, `.devkit/managed/docs/skills/orchestration/` and the projected `orchestration`
  skill directories are removed.

### [AC-07] Skills preset

- **Given** a project with the `essential` bundle installed
- **When** it selects `essential = ["subagents", "skills"]`, then only `essential = ["skills"]`
- **Then** the first sync projects `orchestrate`, `decision-brief`, `code-sweep`, `review-triage` and `polish-skill`
  user-only (`disable-model-invocation: true` for Claude Code, `policy.allow_implicit_invocation: false` under
  `.agents/skills`) with no `DEVKIT:CONTEXT` block, each declared `invocation = "user"` and
  `context_prerequisite = false`; the default selection projects none of them; and the second sync keeps the skills and
  deploys no generic subagent.

### [AC-08] Orchestrate skill

- **Given** the `orchestrate` skill source
- **When** its text is read
- **Then** the stance document's text from `## Who orchestrates` to its end appears byte-identical in its `SKILL.md`;
  the skill adds a roster naming the five generic subagents, routing (parallel read-only `scout` calls for
  investigation, `implementer` instances on disjoint write scopes followed by an independent `reviewer` with
  `roles/code-reviewer.md` for a non-trivial change, `moonshot` with a repository-free brief on request or at a major
  design fork), a before/after working-tree check of every writer on a host whose subagent status is not `native`, and
  a stop-and-report instruction for a missing generic subagent that forbids substituting another subagent type; and
  `roles/code-reviewer.md` grades only a reachable defect or regression as `P1` and a maintainability change with a
  clear payoff as `P2`, drops speculative guards and style remarks, and ends at `P1=0` or after two rounds.

### [AC-09] Self-contained explicit skills

- **Given** the five skill directories of the `skills` preset
- **When** their files are read
- **Then** every file is at most 12288 bytes, every `references/` and `roles/` file is linked from its `SKILL.md` by a
  relative path, no file contains `agentkit`, `setup-scripts`, `disable-model-invocation`, `polish-doc`, a home or
  absolute user path, or a repository document ID; `decision-brief` ships `roles/challenger.md`; `polish-skill` creates
  its scratch directory with `mktemp -d` and applies the `authoring` rules only when that bundle is installed; and each
  of `decision-brief`, `review-triage` and `polish-skill` states it runs only on explicit user invocation.

### [AC-10] Code-sweep skill

- **Given** the `code-sweep` skill source
- **When** its text is read
- **Then** `SKILL.md` links one reference per area (`mcp-surface`, `cli-surface`, `cleanup`, `performance`, `tests`,
  `docs-drift`, `docs-compress`, `docs-split`) with its read condition; it runs only on explicit user invocation; it
  treats `.devkit/managed/` and projected agent files as read-only findings targets where `.devkit/` exists; it keeps
  verified findings, `P1`/`P2`/`P3` priorities with `P3` counted and not presented, one decision round whose behavior
  change or fix records regression evidence without naming a work item, and a local run report with outcome
  `stopped at decision round`, `decided` or `partially decided`; it ends when every verified finding has a recorded
  decision or stays pending and the report is written; and it contains no apply mode, applier subagent, `/spec` or
  other workflow routing. The CLI surface, native test check and docs-drift-without-spec checklist clauses of
  `CAP-DLV-maintenance-sweep` hold for it.

### [AC-11] Maintenance bundle retirement and catalog pin

- **Given** the `devkit-catalog` package
- **When** its bundle tests and the smoke inventory run
- **Then** it registers no `maintenance` entry point and ships no `maintenance` directory, `.devkit/architecture.toml`
  lists no `maintenance` data root, its `pyproject.toml` requires `devkit-essential` with an exact `==` pin equal to
  the essential package version, and the smoke catalog bundle set excludes `maintenance`.

### [AC-12] Delegating catalog skills

- **Given** the `design-explore`, `app-uiux-improve`, `deep-research` and `discovery` delegation references
- **When** their text is read
- **Then** each names the `essential` bundle (not `docs`) as the source of `role-worker`, keeps the stop-and-report
  clause for an unavailable `role-worker`, and permits no other subagent type in its place.

### [AC-13] Stance consumers

- **Given** the `spec-orchestrate` and `spec-delegate` skills, the `planning-worker` and `development-worker`
  contracts, and the adaptive-dev `AGENTS.md` and `adaptive-dev` skill
- **When** their text is read
- **Then** each cites `.devkit/managed/essential/orchestration.md` as its base stance and none cites
  `.devkit/managed/docs/skills/orchestration/`; devkit-docs requires `devkit-essential` with an exact `==` pin; and no
  test or source outside specs and decisions names a `docs:<generic subagent>` role key or
  `.devkit/managed/docs/subagents/`.

### [AC-14] Milestone code-sweep offer

- **Given** the `spec` skill's milestone completion reference
- **When** its text is read
- **Then** it has the agent run `devkit rules check -p hygiene` and review the planned inventory, offers the
  `code-sweep` skill's docs drift area where that skill is projected, and names no `maintenance/sweep` playbook.

### [AC-15] Distribution without devkit-agt

- **Given** the workspace
- **When** `just test-dist` runs
- **Then** it passes without devkit-agt installed.

### [AC-16] Living Spec, guides and reference pages

- **Given** the landed change
- **When** `devkit rules check` runs
- **Then** the Essential Bundle capability `docs/capabilities/distribution/CAP-DIST-essential-bundle.md` exists as an `active` capability with the rules of
  `PROP-essential-package-target`, the capabilities, use cases, architecture pages, reference pages, guides and
  READMEs that named the `docs` bundle as the source of the generic subagents or stance, or the `maintenance` bundle,
  name the `essential` bundle or the `code-sweep` skill instead, and the check reports no violation.

## 5. Assumptions

1. The stance document is the bundle-root file `orchestration.md` (`kind = "document"`), deployed to
   `.devkit/managed/essential/orchestration.md`. The manifest cannot deploy one source file both as a document and
   inside a skill directory, so the `orchestrate` skill embeds the stance text and a test asserts byte identity
   (decision 3's fallback).
2. The replaced projection rules keep their names and IDs (`CAP-DIST-agent-projections#generic-subagents`,
   `#moonshot-subagent`) with the `essential` source; the sweep and agent-guidance replacements use the draft names
   (`#one-code-sweep-skill`, `#exit-without-application`, `#managed-files-protected`, `#orchestration-stance-as-base`,
   `#milestone-code-sweep-offer`), and the kept sweep rule names (`#entry`, `#one-decision-round`,
   `#compact-and-self-contained`) carry the new text.
3. devkit-essential starts at version `0.1.7`, the repository `VERSION`; the release tooling selects later versions.
4. Release notes are written by the release process; this spec states the `docs:<subagent>` to `essential:<subagent>`
   and override path mappings, and the instruction not to select `essential:skills` before the
   `PROP-dispatch-package` cutover, in the devkit-essential README and `CAP-DIST-agent-projections`, where release
   notes draw from.
5. The `code-sweep` run report goes to the repository's materials location where one exists, else to a path the user
   names; no other persistent state is written.
6. The `scripts/releases/install.py` closure roots stay unchanged: devkit-essential reaches every variant that needs
   it through the devkit-docs and devkit-catalog requirements.

## 6. Source feedback

None carried from Planning.
