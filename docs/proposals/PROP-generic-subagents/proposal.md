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

Planning turn 1 evidence: `MAT-subagent-move-evidence` and `envelopes/scout-01.yaml` to `scout-03.yaml`.

- **Q1** (open, user question): the generic read-only critique subagent's name. Envelope kinds are free identifiers
  decoupled from subagent names, and no committed record holds a `challenger-NN.yaml`, so every option keeps the
  envelope kinds (`challenger`, `review`, `reconcile-check`, `ux-review`) and migrates no record. Recommended:
  `reviewer` if the reviewers fold in (Q5), since `challenger` then names one of its roles only.
- **Q2** (settled by the user): overlays are role files. The owning bundle ships them, the caller passes the role
  file path at spawn, and the generic subagent reads it first and follows it as the assignment contract, as
  `role-worker` already does. The payload carries only per-call inputs. Precedence and placement are in §3.
- **Q3** (open, user question): how devkit-catalog declares that its skills need `role-worker` from devkit-docs.
  `bundle.toml` has a closed key set with no dependency key, `devkit-catalog` has no package dependency, and the
  catalog skills already stop and report a missing `role-worker`. Recommended: no mechanism; state the need in the
  catalog README and the cause text.
- **Q4** (open, user question): `role-worker` stays a fourth file, the broadest variant (write, web and delegation),
  and `implementer` stays write-only without delegation or web tools, so the host enforces the wave rule "do not
  delegate". Recommended: keep four files.
- **Q5** (open, user question, from the user's scope input): fold `code-reviewer`, `reconcile-reviewer` and
  `ux-reviewer` into the critique subagent beside `challenger`. Their Claude Code blocks are identical; only Codex
  differs (`code-reviewer` inherits the parent sandbox for test caches and probes, the others set `read-only`), and the
  `skill:` field only adds a projection header. Recommended: fold all four, Codex inheriting the parent sandbox, with
  the support-role snapshot comparison as the boundary it already is.

## 3. Proposed Design & Impact

The Living Spec changes are in `target-docs.md`; the placement decision is `PADR-generic-subagents-in-docs-bundle`.

- **Layering**: the devkit-dist `devkit` bundle keeps only distribution guidance (consumption, resource-kinds,
  in-repo-bundle, content-snapshot) and ships no subagent; the `docs` bundle is the development base and owns the
  generic subagents; spec, docs and catalog add role files. `ARCH-04-1-ecosystem-boundaries` and
  `ARCH-05-4-distribution-components` record "the distribution layer ships no development assets".
- **Generic subagents** in the `docs` bundle's `core` preset, one file per permission set:

  | Subagent | Claude Code tools | Codex | Fixed limits |
  | --- | --- | --- | --- |
  | `role-worker` (moved) | Read, Grep, Glob, Bash, Edit, Write, WebSearch, WebFetch, Agent | emulated, workspace-write | none beyond the role file |
  | `scout` | Read, Grep, Glob, WebSearch, WebFetch, Bash | emulated, read-only | writes only an artifact path both the role file and payload name |
  | critique (Q1 name) | Read, Grep, Glob, Bash; Write and Edit disallowed | emulated; parent sandbox if Q5 folds the reviewers, else read-only | writes only a probe path both name |
  | `implementer` | Read, Grep, Glob, Write, Edit, Bash | emulated, workspace-write | edits only assigned paths; never delegates |

  Each body holds only the generic contract, the procedure `role-worker` follows today: read the named role file
  first and follow it; stop if it is missing or unreadable; without one, the prompt is the assignment; act within the
  stated boundaries; Markdown grants no tool or sandbox permission; wait for any child. The default return is status,
  result, evidence, assumptions and unverified areas, which a role file may replace. No body runs
  `devkit get-context` for a bundle; a role file does.
- **Precedence**: the host tool block and the subagent's fixed limits bind first and no text widens them; the role
  file is the assignment contract (procedure, narrowed boundaries, return fields); the payload carries per-call inputs
  (`diff_scope`, relevant files, effort, boundaries) and may narrow the role file's boundaries but never widen them. A
  payload that contradicts its role file makes the subagent return `needs_input`.
- **Role files**: a bundle ships them as a `document` asset whose files land in `.devkit/managed/<bundle>/roles/<role>.md`
  (overridable like any managed file). Frontmatter: `role`, `subagent` (the generic type to spawn) and an optional
  `skill`. Catalog keeps skill-local `skills/<skill>/roles/` files, so explicit-only skills stay out of every shared
  listing.
  - spec: `challenger`, `scout` and the wave `implementer` contract (`get-context spec`, envelope shape, review loop,
    Do-not-re-ask), plus `code-reviewer`, `reconcile-reviewer` and `ux-reviewer` if Q5 folds them (their `skill:`
    value moves into the role file).
  - docs: `doc-writer` on `implementer` (`get-context docs`, the kind's writing instruction and template, a brief with
    purpose, reader, settled decisions and non-goals). Critique of a written document stays the caller's choice.
- **Workflow roles**: stage roles keep their names (`scout`, `code-reviewer`, `reconcile-reviewer`). The workflow role
  vocabulary adds the receipt's bundle role files, so `[DELEGATE: role=<role> contract=<role file>]` cites the role
  file and the caller spawns the subagent its frontmatter names; `spec-delegate` replaces its literal
  `.devkit/managed/spec/subagents/<role>.md` fallback.
- **Spec keeps** `planning-worker`, `development-worker`, `git-operator`, `triage` and `decomposer` (and the three
  reviewers unless Q5 folds them) as subagents.
- **Migration**: the docs additions and the spec and devkit removals land in one change, because two selected bundles
  shipping one subagent name fail sync with `BUNDLE_CONFLICT`; exact package pins keep every release consistent. A
  same-sync move rewrites native projections and removes unedited old managed copies. Release notes name the moved
  identities (`spec:<role>` and `devkit:role-worker` to `docs:<role>`) for overrides and `[subagents.roles]`.
- **Tests** pinning current locations are listed in `MAT-subagent-move-evidence` §3 (`test_guide_bundle.py`,
  `test_role_contracts.py`, `test_workflows.py`, `test_effort_procedure.py`, `test_steering_guidance.py`,
  `test_bundle_budgets.py`, docs distribution tests, catalog `test_deep_research.py`).
- **Out of scope**: consolidating adaptive subagents (`product-researcher`, `swarm-verifier`, `swarm-worker`) and
  folding `triage` or `decomposer`; both are follow-ups.

### Planning decisions

- Envelope kinds stay unchanged whatever Q1 decides; the kind is a spec record vocabulary, not a subagent name.
- Role files are managed `document` assets under `.devkit/managed/<bundle>/roles/`, not skill-local files, for spec
  and docs: one host-neutral path the workflow vocabulary can resolve.
- Stage role names stay and resolve to role files, so workflow definitions and `[DELEGATE]` consumers keep their role
  names.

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
