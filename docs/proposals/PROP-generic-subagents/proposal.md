---
id: PROP-generic-subagents
title: Generic development subagents in the docs bundle
summary: Move role-worker and generalized scout, critique and implement subagents into the docs bundle as the development-base layer, so any development work can spawn them, and turn the spec-specific roles into overlays passed at spawn time.
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-07
target_area: distribution/
priority: high                        # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (bundles and dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - distribution/
    - delivery/
    - harness/
    - docs/architecture/
    - docs/decisions/
    - docs/development/reference/
    - .devkit/installation.json
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/
    - packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/
    - packages/devkit/src/devkit_agt/bundles/authoring/bundle/
    - packages/devkit-catalog/
    - packages/devkit-docs/tests/
    - packages/devkit-spec/tests/
    - packages/devkit-dist/tests/
    - packages/devkit/src/devkit_agt/features/workflow/
    - packages/devkit/tests/
    - documents/
  excludes:
    - packages/devkit-adaptive/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-generic-subagents] Generic development subagents in the docs bundle

## 1. Background & Hypothesis

devkit ships 18 subagents: 11 in the `spec` bundle (devkit-spec), 6 in `adaptive_dev` (devkit-adaptive) and
`role-worker` in the `devkit` bundle (devkit-dist); devkit-docs and devkit-catalog ship none. Research, critique and
implementation are needed in any development work, yet `scout`, `challenger` and `implementer` hard-wire spec context:
each starts with `devkit get-context spec` and returns spec envelopes (`envelope.md`, `review-loop.md`, `materials/`).

Packages follow two usage patterns: devkit-dist alone serves distribution only, with no devkit development; development
with devkit always installs devkit-docs, which unifies the document structure. Hypothesis: treating the `docs` bundle as
the development-base layer and placing generic subagents there lets every development workflow spawn them, while each
workflow adds its own contract as instructions passed at spawn time.

`ADR-role-worker-subagent` placed `role-worker` in the `devkit` bundle so that it arrives wherever devkit-dist syncs,
without a bundle dependency mechanism. Moving it is a changed decision and needs a superseding ADR.

## 2. Technical Spike Questions

Planning evidence: `MAT-subagent-move-evidence`, `envelopes/scout-01.yaml` to `scout-03.yaml`,
`envelopes/challenger-01.yaml` and the user's answers in `envelopes/answer-01.yaml`. Every question is settled.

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

## 3. Proposed Design & Impact

The Living Spec changes are in `target-docs.md`; the placement decision is `PADR-generic-subagents-in-docs-bundle`.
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

### Planning decisions

- Envelope kinds stay unchanged whatever Q1 decides; the kind is a spec record vocabulary, not a subagent name.
- Role files are managed `document` assets under `.devkit/managed/<bundle>/roles/`, not skill-local files, for spec
  and docs: one host-neutral path the workflow vocabulary can resolve. Renaming stage roles to the generic subagents
  was rejected: a workflow definition names no contract, so the caller could no longer find the role file.
- Stage role names stay and resolve to role files, with the precedence and `[DELEGATE]` fields in §3.
- `reviewer` carries no Codex `sandbox_mode`: one file per permission set holds because Codex enforces no
  per-subagent sandbox (Q5), so the read-only roles and `code-reviewer` share one permission set on every host.

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr generic-subagents "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept generic-subagents --by user records gate:plan-accept and status:
  accepted, then the Planning branch is merged; an eligible draft may instead be accepted with --direct on the base,
  without Planning. Development starts with devkit spec proposal handoff generic-subagents.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-generic-subagents --discard deletes the Planning branch unmerged.
-->
