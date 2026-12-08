---
id: SPEC-orchestration-guidance
title: Orchestrator guidance for every installation
summary: Absorb the owner's /orchestrate stance (plan, delegate execution to parallel subagents with disjoint write scopes, keep conclusions) into a model-invocable docs:core skill that every devkit-docs installation gets and that spec and adaptive-dev cite as their base.
status: in-progress
created: 2026-12-08
related_capabilities:
  - CAP-DOCS-document-model
  - CAP-HARN-agent-guidance
  - CAP-DLV-adaptive-development
  - CAP-DIST-manifest-spec
  - CAP-DIST-agent-projections
  - CAP-DIST-context-and-playbooks
  - CAP-DIST-workspace-ownership
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-orchestration-guidance] Orchestrator guidance for every installation

## 1. Problem Statement & Motivation

Handed off to Development on 2026-12-08 from the accepted Planning of this slug.
- **Preserved Materials**: `docs/materials/2026-12/20261208-orchestration-guidance`
- Target Docs Blueprint: `PROP-orchestration-guidance-target` (Living Spec targets for this plan and reconcile.md)
- Decisions: `ADR-orchestration-stance-as-docs-skill` (home and activation), `ADR-skill-context-prerequisite-switch`
  (the per-skill context switch).
- Planning decisions and spike results: historical Git
  `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/proposal.md`.

The owner uses a personal, explicitly invoked `/orchestrate` skill and rates it highly. Its whole contract is five
lines of stance: delegate the execution and keep the plan and decisions; keep the orchestrator's context lean and take
back conclusions, not file dumps; launch independent tasks together; never give two concurrent subagents overlapping
files to modify; once a task is delegated, wait for its result instead of redoing it.

devkit's own orchestration (`spec-orchestrate` units and waves, `spec-delegate` payloads) is safety-complete but
heavier, and outside `sdd` (adaptive-dev, session work, repositories that install only `docs`) devkit offers no
orchestrator stance at all. Split granularity and between-wave verification on the spec side belong to
`PROP-wave-verification-tiers`, which lands after this spec.

This spec ships the stance as the model-invocable `orchestration` skill of the `docs` bundle's `core` preset, which
every devkit-docs installation gets, and makes the spec and adaptive-dev layers cite it as their base instead of
restating it. Because the `docs` bundle has context sources, sync would prefix the skill with the docs context
prerequisite (about 7 KB) against the lean-context reason the skill exists for; a generic per-skill manifest switch,
`context_prerequisite = false`, lets a bundle author omit that prerequisite from one skill.

## 2. User Stories

- **US-1**: As an agent working with the user on large or multi-part work, I want a loadable orchestrator stance in
  every devkit-docs installation, so that I plan, delegate execution to parallel subagents and keep conclusions
  without the spec bundle.
- **US-2**: As a subagent that loads the stance, I want it to tell me first that my assignment and contract bind over
  it, so that I do not turn into an orchestrator by mistake.
- **US-3**: As a bundle author, I want to declare one skill free of its bundle's context, so that loading it does not
  load the bundle context.
- **US-4**: As a spec or adaptive-dev agent, I want my procedures to cite the stance as their base and keep only what
  their layer adds, so that the generic points are stated once.

## 3. Non-Goals

1. **Scope Excluded**: a guidance fragment or any stance line in the root `AGENTS.md` block; the block gains only the
   generic opt-out sentence of AC-03.
2. **Scope Excluded**: a when-not-to-delegate line, a parallelism floor, a host branch or a degradation clause in the
   skill.
3. **Scope Excluded**: spec split granularity, sequential defaults, `spec-orchestrate`'s between-wave verification
   paragraph and `CAP-DLV-delivery-workflows` rules 22 and 24 (owned by `PROP-wave-verification-tiers`).
4. **Scope Excluded**: the owner's personal `/orchestrate` skill outside this repository, gates, authority,
   integration, the projection matrix, invocation handling and host statuses.
5. **Scope Excluded**: new `feature_dependencies` edges in `.devkit/architecture.toml`, and changes to the receipt
   model in `devkit_dist.features.project`.
6. **Scope Excluded**: setting `context_prerequisite = false` on any skill other than `orchestration`.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Manifest switch validation
- **Given** a bundle whose `skill` asset declares `context_prerequisite = false`, and variants where a skill declares
  `context_prerequisite = "no"` or a non-skill asset (an `instruction`) declares `context_prerequisite = false`
- **When** the manifest is loaded (the path shared by `devkit bundle validate`, discovery and sync)
- **Then** the boolean on a skill loads as `context_prerequisite` `False` (an omitted key loads `True`), and each
  variant raises `BundleError` (`BUNDLE_INVALID`) before any file is written

### [AC-02] Sync omits the prerequisite of an opted-out skill only
- **Given** a bundle with a context source and two skills, one declaring `context_prerequisite = false` and an
  `invocation = "user"` sibling without the key
- **When** the bundle is synchronized for `claude-code` and `codex`
- **Then** the opted-out skill's managed copy and each projection contain no `<!-- DEVKIT:CONTEXT -->` block and equal
  the source bytes, while the sibling's managed copy and projections keep the prerequisite and their native
  invocation settings

### [AC-03] Root block opt-out sentence
- **Given** a selection whose context line names a bundle with a selected skill declaring
  `context_prerequisite = false`, a selection where no named bundle has such a skill, and a selection with no context
  sources
- **When** sync renders the root `AGENTS.md` guidance block
- **Then** the context line of the first ends with exactly `A skill without a context prerequisite needs no load.`,
  and the second and the no-load-required form contain that sentence nowhere

### [AC-04] The `orchestration` skill in `docs:core`
- **Given** a project that selects the `docs` bundle's `core` preset
- **When** the project is synchronized for `claude-code` and `codex`
- **Then** `bundle.toml` registers `orchestration` as a `skill` in `[presets.core]` with `auto` invocation and
  `context_prerequisite = false`; its managed copy and its `.claude/skills/orchestration/` and
  `.agents/skills/orchestration/` projections carry no `DEVKIT:CONTEXT` block and no native explicit-only setting; the
  source ships no `agents/openai.yaml`; and no root block line names the skill

### [AC-05] Skill wording and scope
- **Given** the `orchestration` skill source
- **When** its text is scanned
- **Then** its description names large or multi-part work and the user's request to orchestrate; a "Who orchestrates"
  section comes before the stance and contains "If another agent started you", "follow your assignment and
  contract", "make you split and dispatch work" and "their limits bind over this stance"; the stance contains "keep
  the plan and decisions", "delegate exploration, edits, tests, research and review to subagents", "launch
  independent tasks together", "conclusions, not file dumps", "as finely as disjoint write scopes allow", "never share
  a file to modify" and "wait for its result" (case-insensitive); and the body names no skill id of any workspace
  bundle other than its own and none of the terms Unit, wave or envelope

### [AC-06] Spec layer cites the skill as its base
- **Given** the spec bundle's `spec-orchestrate` and `spec-delegate` skills and its `planning-worker` and
  `development-worker` contracts
- **When** their sources are scanned
- **Then** each contains the managed path `.devkit/managed/docs/skills/orchestration/SKILL.md` and a sentence stating
  that its own sequencing, scope and delegation rules bind over that base; none contains the generic restatements
  listed in `MAT-orchestration-layer-map` §3 as re-scanned on this base; and the spec-layer additions stay (the
  delegation depth limit, waiting for every nested role before ending the turn, the sequential order of a
  `[WAVE_CHECK: sequential]` checklist)

### [AC-07] Adaptive-dev cites the skill as its base
- **Given** the adaptive-dev constitution and the `adaptive-dev` skill
- **When** their sources are scanned
- **Then** the constitution's delegation line and the skill's delegation step name the `docs` bundle's
  `orchestration` skill as their base stance and keep their adaptive-specific parts (assignment recording, role
  boundaries)

### [AC-08] Companions and this workspace
- **Given** the change above
- **When** this repository is synchronized and checked
- **Then** the `resource-kinds` instruction has one line on `context_prerequisite = false`,
  `packages/devkit-docs/README.md` and `guides/install/bundle-recommendations.md` list the skill in `docs:core`,
  `uv run devkit sync --check` and `uv run devkit generated check` exit `0`, and the root `AGENTS.md` block's context
  line ends with the AC-03 sentence

## 5. Assumptions

1. The design and Planning decisions of the accepted Planning (`PROP-orchestration-guidance-target`, the two ADRs and
   `MAT-orchestration-layer-map`) still hold on the handoff base `f5a816c0e`: `PROP-wave-verification-tiers` is
   accepted but not landed, so the restatement scan runs on the files as they are at this base.
2. Rule IDs follow the slugs of the draft names, except one: the **Host guidance block with skill opt-out** draft
   lands as the extended "Context requirement" sub-bullet of the current rule, keeping its name and ID
   `CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md`. The draft's new name was needed only for the
   planned-replacement form, and keeping the ID spares its four existing citations (three tests and
   `DOMAIN-override-lifecycle`).
