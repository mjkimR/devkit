---
id: SPEC-generic-subagents
title: Generic development subagents in the docs bundle
summary: Move role-worker and generalized scout, critique and implement subagents into the docs bundle as the development-base layer, so any development work can spawn them, and turn the spec-specific roles into overlays passed at spawn time.
status: in-progress
created: 2026-12-07
related_capabilities: [CAP-DIST-agent-projections, CAP-DOCS-document-model, CAP-DLV-delivery-roles, CAP-DLV-workflow-orchestration]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-generic-subagents] Generic development subagents in the docs bundle

## 1. Problem Statement & Motivation

Handed off from proposal PROP-generic-subagents on 2026-12-07.
- **Preserved Materials**: `docs/materials/2026-12/20261207-generic-subagents`
- Target Docs Blueprint: `PROP-generic-subagents-target` (Living Spec targets for this plan and reconcile.md)
- Placement decision: `ADR-generic-subagents-in-docs-bundle`, superseding in part `ADR-role-worker-subagent`.

devkit ships 18 subagents: 11 in the `spec` bundle, 6 in `adaptive_dev` and `role-worker` in the devkit-dist
`devkit` bundle. Research, critique and implementation are needed in any development work, yet `scout`,
`challenger`, `implementer` and the spec reviewers each start with `devkit get-context spec` and return spec
envelopes, so no other workflow can spawn them. Development with devkit always installs devkit-docs, whose `docs`
bundle is auto-selected, while devkit-dist alone serves distribution only (`MAT-subagent-move-evidence` §2).

The change makes the `docs` bundle the development base: it ships four generic subagents (`role-worker`, `scout`,
`reviewer`, `implementer`), one file per host permission set, and each workflow specializes them with role files
the caller names at spawn time. The spec roles become spec role files; the stage role names, envelope kinds and
workflow definitions stay.

## 2. User Stories

- **US-1**: As an agent in any development workflow, I want generic research, critique and implementation subagents
  from the `docs` bundle so that I can delegate without loading spec context.
- **US-2**: As a spec Host or worker, I want the spec stage roles to resolve to spec role files on those generic
  subagents so that `[DELEGATE]` still tells me which contract and which subagent to use.
- **US-3**: As an agent delegating a document draft, I want a `doc-writer` role file so that the draft follows the
  document system's writing instructions and templates.
- **US-4**: As a project maintainer upgrading devkit, I want the move to land in one sync so that old projections
  and managed copies are replaced without a `BUNDLE_CONFLICT`.

## 3. Non-Goals

1. **Scope Excluded**: consolidating the adaptive subagents (`product-researcher`, `swarm-verifier`,
   `swarm-worker`) or folding `triage` or `decomposer` into a generic subagent; both are follow-ups.
2. **Scope Excluded**: a bundle dependency mechanism; the catalog states its need for the `docs` bundle in its
   README and stop-cause text only.
3. **Scope Excluded**: renaming stage roles, envelope kinds or migrating envelope records.
4. **Scope Excluded**: a new package or bundle, and a projection or sync code change in devkit-dist beyond its
   `devkit` bundle and tests.
5. **Scope Excluded**: an automatic migration of project overrides or `[subagents.roles."<bundle>:<asset>"]`
   entries; the mapping is a release-note item.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The docs bundle projects four generic subagents
- **Given** a project that selects the `docs` bundle's `core` preset and the agents `claude-code`, `codex` and
  `antigravity`
- **When** `devkit sync` runs
- **Then** `.claude/agents/<name>.md`, `.codex/agents/<name>.toml` and `.agents/agents/<name>.md` exist for each of
  `role-worker`, `scout`, `reviewer` and `implementer`, with the statuses and native settings of the host table in
  §5, Proposed Design (Claude Code tools for `reviewer` exactly `Read, Grep, Glob, Bash` with `disallowedTools: [Write, Edit]`;
  no `sandbox_mode` in `.codex/agents/reviewer.toml`), and the receipt records each as a `docs` bundle `subagent`
  asset.

### [AC-02] Generic subagent contracts follow the role file within fixed limits
- **Given** each of the four generic subagent sources in the `docs` bundle
- **When** its body is read
- **Then** it directs the child to read the role file its prompt names first and follow it, to stop and return the
  cause when that file is missing or unreadable, and to treat the prompt as the assignment when none is named
- **And** it states that the host tool block and fixed limits bind before any text, that a role file and the payload
  narrow boundaries and set return fields but never widen them, and that a payload contradicting the role file
  makes the child return `needs_input`
- **And** `reviewer` states that it modifies, stages and commits nothing except throwaway probes inside the probe
  path class its role file permits and that its write boundary rests on the caller's before/after snapshot
  comparison; `scout` writes only inside the artifact path class its role file permits; `implementer` edits only
  its assigned paths and never delegates; `role-worker` delegates only independent work, preferring `role-worker`
  or a fitting dedicated subagent over `general-purpose`
- **And** no generic body contains `devkit get-context` or a `.devkit/managed/spec/` path.

### [AC-03] The spec bundle ships role files instead of the moved subagents
- **Given** the `spec` bundle source
- **When** its manifest and `roles/` directory are read
- **Then** its `core` preset ships a `document` asset whose files land at `.devkit/managed/spec/roles/<role>.md`
  for `challenger`, `code-reviewer`, `reconcile-reviewer` and `ux-reviewer` (frontmatter `subagent: reviewer`),
  `scout` (`subagent: scout`) and `implementer` (`subagent: implementer`), each running
  `uv run devkit get-context spec` once and returning the fields of its envelope kind (`challenger`, `review`,
  `reconcile-check`, `ux-review`, `scout`) or, for `implementer`, its factual return
- **And** `code-reviewer`, `reconcile-reviewer` and `ux-reviewer` keep their `skill` value and `code-reviewer`
  keeps its probe path
- **And** the spec bundle's `subagent` assets are exactly `planning-worker`, `development-worker`, `git-operator`,
  `triage` and `decomposer`.

### [AC-04] The devkit bundle ships no subagent
- **Given** the devkit-dist `devkit` bundle
- **When** its manifest is read and a project syncs it without the `docs` bundle
- **Then** its `core` preset holds only the instructions `consumption`, `resource-kinds`, `in-repo-bundle` and
  `content-snapshot`, and the sync writes no `.claude/agents/role-worker.md`.

### [AC-05] The docs bundle ships the doc-writer role and routes to it
- **Given** the `docs` bundle source
- **When** `roles/doc-writer.md` and the `document-writing` instruction are read
- **Then** `doc-writer` declares `subagent: implementer` and directs the child to run
  `uv run devkit get-context docs`, read the writing instruction and template of the document kind it writes, work
  from a brief naming purpose, reader, settled decisions and non-goals, and leave critique to the caller
- **And** `document-writing` tells an agent that delegates a document draft to spawn `implementer` with the
  `doc-writer` role file.

### [AC-06] Stage roles resolve to role files with their subagent
- **Given** a workspace whose receipt holds a `docs` `subagent` asset `scout` and a `spec` `document` file
  `.devkit/managed/spec/roles/scout.md` declaring `role: scout` and `subagent: scout`
- **When** `devkit workflow next` reaches a stage with `role: scout` and isolation `preferred`
- **Then** stdout carries `[DELEGATE: role=scout isolation=preferred contract=.devkit/managed/spec/roles/scout.md
  subagent=scout]` and the JSON `delegate` object is
  `{"role": "scout", "isolation": "preferred", "contract": ".devkit/managed/spec/roles/scout.md", "subagent": "scout"}`
- **And** an override `.devkit/overrides/spec/roles/scout.md` recorded in the receipt is cited instead of the
  managed copy
- **And** a role backed only by a `subagent` asset or by a `roles_dir` file without `subagent:` yields
  `[DELEGATE: ...]` without `subagent=` and `"subagent": null`; a `roles_dir` file that declares `subagent: <name>`
  yields `subagent=<name>`.

### [AC-07] Invalid role files fail validation
- **Given** two selected bundles that each ship a role file declaring `role: critic`, or one role file whose
  `subagent` names no subagent asset or full `roles_dir` contract
- **When** `devkit workflow validate` runs
- **Then** it exits `1` and its top-level `errors` hold `ROLE_FILE_CONFLICT` naming both paths, or
  `ROLE_SUBAGENT_UNKNOWN` naming the role file and the missing subagent, respectively
- **And** a workspace whose role files are valid reports neither code and exits `0`.

### [AC-08] A subagent moves between bundles in one sync
- **Given** a project synced with bundle `a` shipping subagent `helper` and bundle `b` shipping none, with an
  override of `a:helper`
- **When** an upgrade moves `helper` to bundle `b` and `devkit sync` runs once
- **Then** the sync succeeds without `BUNDLE_CONFLICT`, `.devkit/managed/a/subagents/helper.md` is removed,
  `.devkit/managed/b/subagents/helper.md` exists, the projections cite the `b` contract, the receipt records
  `helper` under `b`, and `devkit override list` still names the `a:helper` override.

### [AC-09] The spec delegation procedure spawns a role file's subagent
- **Given** the `spec-delegate` skill and its `hosts` reference
- **When** they are read
- **Then** they direct the caller to read host status and `x-git-actions` from the contract of the subagent
  `[DELEGATE]` names in `subagent=`, spawn that subagent and pass the absolute role file path with the per-call
  payload, and they contain no `.devkit/managed/spec/subagents/<role>.md` fallback.

### [AC-10] Catalog delegation names the docs bundle
- **Given** the devkit-catalog README and the orchestration references of `deep-research`, `design-explore` and
  `app-uiux-improve`
- **When** they are read
- **Then** the README states that its delegating skills need `role-worker` from the `docs` bundle, and each
  stop-cause text names a deselected `docs` bundle, never a deselected `devkit` bundle.

### [AC-11] This repository runs on the moved assets
- **Given** this repository after the change
- **When** `uv run devkit sync --check` and `uv run devkit workflow validate` run
- **Then** both exit `0`, `.claude/agents/reviewer.md` exists and `.claude/agents/challenger.md` does not.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

Planning evidence: `MAT-subagent-move-evidence`, historical Git `e36a6175993f6d832fd06cfa42d3de65b97b406f:docs/proposals/PROP-generic-subagents/envelopes/scout-01.yaml` to `scout-03.yaml`,
historical Git `e36a6175993f6d832fd06cfa42d3de65b97b406f:docs/proposals/PROP-generic-subagents/envelopes/challenger-01.yaml` and the user's answers in historical Git `e36a6175993f6d832fd06cfa42d3de65b97b406f:docs/proposals/PROP-generic-subagents/envelopes/answer-01.yaml`. Every question is settled.

- **Q1** (settled by the user): the generic read-only critique subagent is `reviewer`, the existing vocabulary for
  read-only judgment. Envelope kinds are free identifiers decoupled from subagent names, and no committed record holds
  a `challenger-NN.yaml`, so the kinds (`challenger`, `review`, `reconcile-check`, `ux-review`) stay and no record
  migrates. Skill-local role files of near names (adaptive-dev `roles/reviewer.md`, catalog `roles/critic.md` and
  `roles/idea-challenger.md`) are not subagents and stay.
- **Q2** (settled by the user): overlays are role files. The owning bundle ships them, the caller passes the role
  file path at spawn, and the generic subagent reads it first and follows it as the assignment contract, as
  `role-worker` already does. The payload carries only per-call inputs. Precedence and placement are in §3.
- **Q3** (settled by the user): no dependency mechanism. The devkit-catalog README states that its delegating skills
  need `role-worker` from the `docs` bundle, and the catalog stop-cause text names a deselected `docs` bundle.
- **Q4** (settled by the user): four generic files. `role-worker` stays the broadest variant (write, web and
  delegation) and `implementer` stays write-only without delegation or web tools. Claude Code and Antigravity
  enforce that through their tool lists; Codex has no tool allowlist, so there both rest on text.
- **Q5** (settled by the user; `challenger-01` findings 3 and 4): all four spec reviewers, `challenger`,
  `code-reviewer`, `reconcile-reviewer` and `ux-reviewer`, fold into `reviewer` as spec role files. `reviewer` takes
  the `code-reviewer` host settings: no Codex sandbox override, and on Claude Code Read, Grep, Glob and Bash with Write
  and Edit disallowed. This loses no Codex-enforced guarantee: current Codex documentation states that a subagent
  inherits the parent session's sandbox and that an agent file's `sandbox_mode` does not override it, and devkit
  already projects these roles to Codex as `emulated` (`MAT-subagent-move-evidence` §5). The guard stays the
  caller's before/after snapshot comparison, as today; on Claude Code, Bash can still write unless the project's
  `permissions.deny` blocks it, also as today. Folded roles share one model level, a release-note item.
- **Q6** (settled by the user; `challenger-01` finding 6): a project `[workflow] roles_dir` file stays a full
  subagent contract spawned under its own name, as today, unless its frontmatter declares `subagent:`, which makes it
  an overlay on that generic subagent.
- **Q7** (settled by the user; `challenger-01` finding 10): the `document-writing` instruction gains one conditional
  sentence: when delegating a document draft, spawn `implementer` with the `doc-writer` role file.

### 3. Proposed Design & Impact

The Living Spec changes are in `target-docs.md`; the placement decision is `ADR-generic-subagents-in-docs-bundle`.
The design below applies the settled answers of §2.

- **Layering**: the devkit-dist `devkit` bundle keeps only distribution guidance (consumption, resource-kinds,
  in-repo-bundle, content-snapshot) and ships no subagent; the `docs` bundle is the development base and owns the
  generic subagents; spec, docs and catalog add role files. `ARCH-04-1-ecosystem-boundaries` and
  `ARCH-05-4-distribution-components` record "the distribution layer ships no development assets".
- **Generic subagents** in the `docs` bundle's `core` preset, one file per permission set. Statuses and settings come
  from today's contracts:

  | Subagent | Claude Code | Codex | Antigravity | Fixed limits |
  | --- | --- | --- | --- | --- |
  | `role-worker` (moved) | native: Read, Grep, Glob, Bash, Edit, Write, WebSearch, WebFetch, Agent | emulated, workspace-write | unverified: view_file, grep_search, replace_file_content, run_command; sandbox | none beyond the role file |
  | `scout` (`level: compact`) | native: Read, Grep, Glob, WebSearch, WebFetch, Bash | emulated, read-only | native: view_file, grep_search, run_command; sandbox | writes nothing outside the artifact path class its role file permits |
  | `reviewer` | native: Read, Grep, Glob, Bash; Write and Edit disallowed | emulated, no sandbox override (parent sandbox) | native: view_file, grep_search, run_command; sandbox | modifies, stages and commits nothing except throwaway probes inside the probe path class its role file permits |
  | `implementer` | emulated: Read, Grep, Glob, Write, Edit, Bash | emulated, workspace-write | unverified: view_file, grep_search, replace_file_content, run_command; sandbox | edits only assigned paths; never delegates |

  Each body holds only the generic contract, the procedure `role-worker` follows today: read the named role file
  first and follow it; stop if it is missing or unreadable; without one, the prompt is the assignment; act within the
  stated boundaries; Markdown grants no tool or sandbox permission; wait for any child. The default return is status,
  result, evidence, assumptions and unverified areas, which a role file may replace. No body runs
  `devkit get-context` for a bundle; a role file does.
- **Precedence**: the host tool block and the subagent's fixed limits bind first and no text widens them; the role
  file is the assignment contract (procedure, the class of paths it may write, return fields); the payload carries
  per-call inputs (`diff_scope`, relevant files, effort, boundaries, the instance of a permitted path class) and may
  narrow the role file's boundaries but never widen them. A payload that contradicts its role file makes the
  subagent return `needs_input`.
- **Role files**: a bundle ships them as a `document` asset whose files land in
  `.devkit/managed/<bundle>/roles/<role>.md` (rendered, overridable and recorded in the receipt like any managed
  document). Frontmatter: `role`, `subagent` (the generic type to spawn) and an optional `skill`. Catalog keeps
  skill-local `skills/<skill>/roles/` files, so explicit-only skills stay out of every shared listing.
  - spec: `challenger`, `code-reviewer`, `reconcile-reviewer` and `ux-reviewer` on `reviewer` (their `skill:` value
    moves into the role file; `code-reviewer` keeps its probe path), `scout` on `scout`, and the wave `implementer`
    contract (`get-context spec`, envelope shape, review loop, Do-not-re-ask) on `implementer`.
  - docs: `doc-writer` on `implementer` (`get-context docs`, the kind's writing instruction and template, a brief with
    purpose, reader, settled decisions and non-goals), cited by one conditional sentence in `document-writing`.
    Critique of a written document stays the caller's choice.
- **Workflow roles**: stage roles keep their names (`scout`, `code-reviewer`, `reconcile-reviewer`). The role
  vocabulary adds every receipt document file under `.devkit/managed/<bundle>/roles/` (or its override) whose
  frontmatter declares `role` and `subagent`. A project `roles_dir` file stays a full contract spawned under its own
  name unless it declares `subagent:`, which makes it an overlay. A role file wins over a subagent asset of the same
  name; one role name
  shipped as a role file by two selected bundles is a validation error; a `subagent` value that names no subagent in
  the vocabulary is a validation error. `[DELEGATE: role=<role> isolation=<level> contract=<role file>
  subagent=<generic>]` names both; the caller reads host status and `x-git-actions` from the generic subagent's
  contract, spawns that subagent and passes the role file path. `spec-delegate` and its `hosts.md` change accordingly
  and drop the literal `.devkit/managed/spec/subagents/<role>.md` fallback.
- **Spec keeps** `planning-worker`, `development-worker`, `git-operator`, `triage` and `decomposer` as subagents.
- **Migration**: the docs additions and the spec and devkit removals land in one change, because two selected bundles
  shipping one subagent name fail sync with `BUNDLE_CONFLICT`; exact package pins keep every release consistent. A
  same-sync move rewrites native projections and removes unedited old managed copies. Release notes map each identity
  (`devkit:role-worker` to `docs:role-worker`, `spec:scout` to `docs:scout`, `spec:implementer` to
  `docs:implementer`, and `spec:challenger`, `spec:code-reviewer`, `spec:reconcile-reviewer` and `spec:ux-reviewer`
  to `docs:reviewer`, which then share one model level) and each override (procedure to `.devkit/overrides/spec/roles/<role>.md`, host
  settings to `.devkit/overrides/docs/subagents/<generic>.md`). Development confirms that sync reports an override
  of a removed asset, or adds that notice with a test.
- **Catalog**: no dependency mechanism; the devkit-catalog README states that its delegating skills need the `docs`
  bundle's `role-worker`, and the stop-cause text "a deselected devkit bundle" becomes "a deselected docs bundle".
- **Tests** pinning current locations are listed in `MAT-subagent-move-evidence` §3.
- **Out of scope**: consolidating adaptive subagents (`product-researcher`, `swarm-verifier`, `swarm-worker`) and
  folding `triage` or `decomposer`; both are follow-ups.

#### Planning decisions

- Envelope kinds stay unchanged whatever Q1 decides; the kind is a spec record vocabulary, not a subagent name.
- Role files are managed `document` assets under `.devkit/managed/<bundle>/roles/`, not skill-local files, for spec
  and docs: one host-neutral path the workflow vocabulary can resolve. Renaming stage roles to the generic subagents
  was rejected: a workflow definition names no contract, so the caller could no longer find the role file.
- Stage role names stay and resolve to role files, with the precedence and `[DELEGATE]` fields in §3.
- `reviewer` carries no Codex `sandbox_mode`: one file per permission set holds because Codex enforces no
  per-subagent sandbox (Q5), so the read-only roles and `code-reviewer` share one permission set on every host.
