---
id: SPEC-bundle-guidance-dedup
title: Deduplicate bundle guidance across bundles
summary: Give each restated rule in the spec, docs, devkit, harness, starter, app-uiux-improve and maintenance bundles one owner, move rarely needed always-loaded instructions out of per-context cost, shorten the generated guidance block and drop repository-specific examples from shipped text.
status: in-progress
created: 2026-12-10
related_capabilities: [CAP-DIST-workspace-ownership, CAP-HARN-agent-guidance, CAP-DLV-uiux-improvement]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-bundle-guidance-dedup] Deduplicate bundle guidance across bundles

## 1. Problem Statement & Motivation

Several shipped bundles restate the same rule in two to five places: the receipt-commit rule in the devkit and harness
constitutions, the Codex sandbox rule in four spec role files, the scope-extension record format in four spec files,
the accept/handoff sequence in five spec files, the playbook invocation guard in five playbooks, and the ADR
supersession and retire procedures across docs instructions, rule guides and templates. Each copy drifts on its own,
and every agent context pays for the always-loaded ones: the devkit bundle lists four instruction headers although two
(`content-snapshot`, `resource-kinds`) serve rare tasks, and the generated `AGENTS.md` block states the managed-file
rule twice. Some shipped text also names this repository's own commands or an opt-in bundle by name.

## 2. User Stories

- **US-1**: As an agent loading a bundle context, I want each rule stated once with pointers elsewhere, so that I read
  less and never meet two diverging copies.
- **US-2**: As a maintainer, I want rarely needed guidance outside the always-loaded set, so that every agent context
  costs fewer bytes without losing the guidance.

## 3. Non-Goals

1. **Scope Excluded**: root `AGENTS.md` lines outside the managed block; hygiene-phase rules in CI; merging the UX
   rules (`ux_links`, `ux_coverage`); removing the host hook kind, embedding search, the viewer or adaptive-dev; the
   wave-attempt recording duplication between `worker-records.md` and `waves.md`; integration-step deduplication
   beyond the isolated-execution example and the orchestrate skill's restated integrate steps; the docs glossary
   block, the docs orchestration skill and the five docs subagents.
2. **Behavior**: no command, record format, rule finding or workflow gate changes; only guidance text, asset kinds and
   placement, the generated guidance block wording and their test pins change.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] devkit and harness bundles keep one owner per rule
- **Given** the devkit and harness bundles after this change
- **When** `uv run devkit get-context devkit` runs in this repository
- **Then** its `instructions` list holds exactly `consumption` and `in-repo-bundle`, `uv run devkit playbook get
  devkit/content-snapshot` returns the snapshot procedure, the asset-kind table is in the `in-repo-bundle` body, the
  receipt-commit rule appears only in the harness constitution, and the `config template --print` and asset-placement
  statements each appear in one file with a pointer from the other.

### [AC-02] The generated guidance block states the managed-file rule once
- **Given** a project with installed bundles
- **When** `devkit sync` renders the root `AGENTS.md` block
- **Then** one line covers `.devkit/managed/`, projected agent files and the markers, the bundle line names the bundles
  that need `get-context` without repeating every installed bundle, and `CAP-DIST-workspace-ownership` and
  `ARCH-08-2-resource-taxonomy`, which own the block's content, describe the rendered lines.

### [AC-03] Spec bundle rules have one owner each
- **Given** the spec bundle after this change
- **When** a reader searches for the Codex `workspace-write` rule, the scope-extension record format and adjacency
  definition, the accept/handoff sequence, the playbook invocation guard and the envelope kind list
- **Then** each is stated in one owner file and every other former location links to it in at most one line,
  `classification.md` names no opt-in bundle, `isolated-execution.md` holds no `just` recipe of this repository, and
  the orchestrate skill points to `spec-integrate` instead of restating its steps.

### [AC-04] Docs bundle procedures have one owner each
- **Given** the docs bundle after this change
- **When** a reader looks up ADR supersession, retire/archive, summary, steering-document and reference mechanics
- **Then** `decision-writing` owns supersession, the `decision_supersession` guide holds a finding-to-fix table, the
  decision template comments point to the instruction, `living-spec-writing` owns retire/archive with the
  `id_convention` guide pointing to it, and the summary, steering and reference mechanics live in their rule guides
  with one-line pointers in `living-spec-writing`; the bundle still ships 11 instructions.

### [AC-05] The maintenance sweep leaves link and CLI checks to the rules
- **Given** the maintenance sweep's `docs-drift.md` reference
- **When** a sweep reads its §2 checklist
- **Then** it runs `devkit rules check` for links and CLI invocations instead of restating them, and keeps the
  environment-variable and configuration-key checks.

### [AC-06] Starter and app-uiux-improve carry no duplicate or bundled human guide
- **Given** the starter and app-uiux-improve bundles after this change
- **When** a project selects them
- **Then** the starter bundle ships the `review-flow` playbook and no `review` skill, and the app-uiux-improve human
  usage guide lives at `guides/bundles/app-uiux-improve.md`, outside the bundle tree, with every link, capability
  statement and test updated.

### [AC-07] Repository checks pass and context cost drops
- **Given** the combined change
- **When** `just lint-check`, `just check`, `just test-affected`, `uv run devkit rules check` and
  `uv run devkit sync --check` run
- **Then** each exits 0 and the byte size of `uv run devkit get-context devkit` output is lower than its 2021 bytes
  before the change.
