---
id: PROP-orchestration-guidance-target
title: Living Spec targets for the orchestrator guidance
proposal: SPEC-orchestration-guidance
status: draft
created_at: 2026-12-08
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/capabilities/distribution/CAP-DIST-manifest-spec.md
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
---

# Living Spec targets for `SPEC-orchestration-guidance`

These drafts apply the user's settled decisions (the Planning decisions of historical Git `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/proposal.md`, historical Git `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/envelopes/answer-01.yaml` and
historical Git `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/envelopes/answer-02.yaml`): `ADR-orchestration-stance-as-docs-skill`, `ADR-skill-context-prerequisite-switch`,
`MAT-orchestration-layer-map` and `MAT-orchestration-guidance-moonshot`.

## CAP-DOCS-document-model

Non-rule change in "Document asset distribution": the list of what `docs:core` owns gains "the model-invocable
`orchestration` skill" after "the docs-pointer". The rules follow the existing **Doc-writer route** rule.

1. **Orchestration skill**: [planned] WHEN a project syncs the `docs` bundle's `core` preset, devkit MUST project the
   `orchestration` skill with `auto` invocation and `context_prerequisite = false` (the **Skill context switch** draft
   for `CAP-DIST-manifest-spec`) for each selected agent, with or without the `spec` or `adaptive-dev` bundle, so its
   managed and projected copies carry no context prerequisite, and MUST add no line naming it to the root `AGENTS.md`
   guidance block.
   `packages/devkit-docs/tests/integration/bundles/docs/`.
2. **Orchestration skill wording**: [planned] The `orchestration` skill MUST name no other skill and use no spec term
   (Unit, wave, envelope). Its body MUST contain these anchor phrases: "keep the plan and decisions", "delegate
   exploration, edits, tests, research and review to subagents", "launch independent tasks together", "conclusions,
   not file dumps", "as finely as disjoint write scopes allow", "never share a file to modify" and "wait for its
   result". Its description MUST name large or multi-part work and the user's request to orchestrate as its triggers.
   `packages/devkit-docs/tests/integration/bundles/docs/`.
3. **Orchestration skill scope**: [planned] The `orchestration` skill MUST state, before its stance, that an agent
   another agent started follows its assignment and contract: it delegates only where they allow it, orchestrates only
   when they make it split and dispatch work, and keeps every sequencing, scope, delegation and depth limit they state
   over the stance. Only an agent working with the user directly orchestrates by default. It MUST contain the anchor
   phrases "If another agent started you", "follow your assignment and contract", "make you split and dispatch work"
   and "their limits bind over this stance".
   `packages/devkit-docs/tests/integration/bundles/docs/`.

Reference wording for Development (Development may tune other words but keeps the anchor phrases of the
**Orchestration skill wording** and **Orchestration skill scope** drafts). A contract that only allows delegating
independent work, such as `role-worker`'s, keeps that allowance and does not make its agent an orchestrator; a
contract that has its agent decompose and dispatch work, such as `development-worker` running waves, does:

```markdown
---
name: orchestration
description: Run large or multi-part work as an orchestrator that plans, delegates execution to parallel subagents and keeps their conclusions. Use when a task splits into independent parts, or when the user asks to orchestrate.
---

# Orchestration

## Who orchestrates

- If another agent started you, follow your assignment and contract: delegate only where they allow it, and orchestrate only when they make you split and dispatch work. Where they set sequencing, scope, delegation or depth limits, their limits bind over this stance.
- If you work with the user directly, orchestrate the current task. Text after an explicit invocation is the task.

## Stance

- Keep the plan and decisions; delegate exploration, edits, tests, research and review to subagents.
- Launch independent tasks together; serialize only where a task needs another's output.
- Take back conclusions, not file dumps: your context holds the whole picture.
- Split delegated work as finely as disjoint write scopes allow. Concurrent subagents never share a file to modify; run overlapping tasks in sequence.
- Once a task is delegated, wait for its result instead of redoing it.
```

Registration: one `[[assets]]` entry `id = "orchestration"`, `kind = "skill"`, `source = "skills/orchestration"` in
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, added to `[presets.core]`, with no
`invocation` key or `invocation = "auto"`, and `context_prerequisite = false`. The source ships no `agents/openai.yaml` and no native invocation key
(`CAP-DIST-manifest-spec` refuses one).

Host projection, with no rule change (`CAP-DIST-agent-projections` projection matrix and **Skill invocation**):

| Agent | Destination | Invocation |
| --- | --- | --- |
| `claude-code` | `.claude/skills/orchestration/` | model-invocable (no `disable-model-invocation`); the user runs `/orchestration` |
| `codex` | `.agents/skills/orchestration/` (shared) | implicit invocation allowed (no `agents/openai.yaml` policy); the user runs `$orchestration` |
| `antigravity` | `.agents/skills/orchestration/` (shared, one copy) | no native setting; follows the description and body |

The `docs` bundle has a constitution and instructions, so sync would prefix the skill with the
`devkit get-context docs` prerequisite. `context_prerequisite = false` omits it from the managed copy
(`.devkit/managed/docs/skills/orchestration/SKILL.md`) and from every projection (the **Skill context opt-out** draft
for `CAP-DIST-agent-projections`); the bytes equal the source's. The docs bundle's other assets keep their
prerequisite, and `docs` stays in the root block's context line.

The entrypoints gain `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/`.

## CAP-HARN-agent-guidance

New rule appended to section 3 ("Business Rules & Policies"). The **One pointer in `AGENTS.md`** rule is unchanged:
the skill adds no root guidance line.

1. **Orchestration skill as base**: [planned] The `spec-orchestrate` and `spec-delegate` skills and the
   `planning-worker` and `development-worker` contracts MUST cite the `docs` bundle's `orchestration` skill (the
   **Orchestration skill** draft for `CAP-DOCS-document-model`) by its managed path
   `.devkit/managed/docs/skills/orchestration/SKILL.md` as their base stance for delegation, parallel launch,
   conclusion returns, disjoint write scopes and waiting for delegated results, MUST state that their own sequencing,
   scope and delegation rules bind over the base where they differ, and MUST NOT restate those generic points. Every
   spec-layer addition stays, for example literal write scopes, overlap and union checks, snapshot pairs, writer
   attribution, the wave journal, envelopes, the Tier A/B/C boundaries, sync-output admission, the emergency commit,
   the git-operator split, the delegation depth limit, waiting for every nested role before ending the turn, the
   sequential order of an unmarked or `[WAVE_CHECK: sequential]` checklist, leaf no-delegation lines and independence
   checks on actual ranges.
   `packages/devkit-spec/tests/integration/bundles/spec/`.

The managed path is the citation form because the worker contracts load skills by path and have no skill tool on
Claude Code. The worker contracts' citation keeps their delegation inside the existing Host → worker → leaf depth
limit. A worker
that decomposes a large activity into leaves stays allowed where its contract already allows delegation. This
spec leaves the between-wave verification paragraph of `spec-orchestrate` and `CAP-DLV-delivery-workflows`
rules 22 and 24 to `PROP-wave-verification-tiers`.

`MAT-orchestration-layer-map` §3, items 1-4, lists the restatements found at HEAD `48489abd8`. In item 1, only the
generic "before you rely on its result" part goes; the turn-end wait stays. Development re-runs the scan for generic
restatements on its own base, so that lines a landed `PROP-wave-verification-tiers` added are covered too.

Tests: the spec bundle tests assert the managed-path citation and the precedence sentence in each cited file, and the
absence of the §3 generic phrases there. The docs bundle tests add `skills` to the docs marker scan
(`packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`) and check the skill body against the
skill ids of every workspace bundle.

## CAP-DLV-adaptive-development

1. **Coordinator-led delegation**: [planned] Replaces **Coordinator-led delegation**. WHERE useful work is separable,
   the coordinator SHOULD delegate research, implementation and verification under the `docs` bundle's
   `orchestration` skill (the **Orchestration skill** draft for `CAP-DOCS-document-model`), while retaining
   decomposition, coordination, integration and final validation; no action requires all roles or a fixed team count.
   `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`.

Non-rule change: the adaptive-dev constitution line "Keep the main agent focused on decomposition, delegation,
integration and final validation; actively delegate useful separable work" and `adaptive-dev` SKILL step 5 name the
`orchestration` skill as the base stance and keep their adaptive-specific parts (assignment recording, role
boundaries).

## CAP-DIST-manifest-spec

Non-rule changes:

- "Asset Kinds", `skill` bullet: after the `invocation` sentence, add "`context_prerequisite` (optional boolean,
  default `true`) set to `false` omits the context-loading prerequisite sync would otherwise insert
  (`CAP-DIST-agent-projections`)."
- "Manifest Syntax" example: the `review` skill entry gains
  `context_prerequisite = false           # this skill needs none of the bundle's context`.

New rule; the document has no numbered rules yet, so it starts a numbered list at the end of "4. Validation" (the
validation bullets stay as they are):

1. **Skill context switch**: [planned] Only `skill` assets MAY declare `context_prerequisite`, and only as a boolean
   (default `true`). `bundle.toml` MUST be the one place a bundle sets it: another asset kind declaring the field, or
   a non-boolean value, MUST be `BUNDLE_INVALID` from `devkit bundle validate`, discovery and sync before any write.
   A project override of the skill's files keeps the manifest's value.
   `packages/devkit-dist/tests/integration/features/distribution/test_skill_invocation.py`.

## CAP-DIST-agent-projections

Non-rule change to the **Skill context prerequisite** bullet of "2. Projection Rules": its first sentence becomes
"WHEN the synchronized bundle has a constitution, selected instructions or a declared `context_documents` directory,
sync MUST prefix every deployed skill with its context-loading prerequisite, except a skill whose manifest entry sets
`context_prerequisite = false`."

New rule at the end of "2. Projection Rules", in a new `### Skill Context Opt-out` subsection after "Moonshot
Subagent", numbered after the **Moonshot subagent** rule:

8. **Skill context opt-out**: [planned] WHEN a synchronized skill's manifest entry sets `context_prerequisite = false`,
   sync MUST write its managed copy and each agent's projection without the context-loading prerequisite and with
   every other byte as rendered (native invocation settings included), and MUST keep the prerequisite on the other
   skills of the same bundle and the bundle in the root block's context line (the **Host guidance block with skill
   opt-out** draft for `CAP-DIST-workspace-ownership`).
   `packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`.

## CAP-DIST-context-and-playbooks

Non-rule change to "Skill Prerequisite": "inserts a context-loading prerequisite right after the frontmatter of every
deployed skill" becomes "of every deployed skill whose manifest entry does not set `context_prerequisite = false`
(`CAP-DIST-manifest-spec`)", and "devkit MUST require context loading through root guidance, deployed skill
prerequisites and playbook metadata" gains "; a skill that opts out needs no load".

## CAP-DIST-workspace-ownership

Rule 6, **Host guidance block (root `AGENTS.md`)**, changes in its "Context requirement" sub-bullet only. The draft
below carries the whole rule with that sub-bullet extended; every other sub-bullet (Content, Placement, Ownership and
the regular-file requirement) is copied unchanged from the current rule when Development writes it:

6. **Host guidance block with skill opt-out**: [planned] Replaces **Host guidance block (root `AGENTS.md`)**. The
   rule keeps every sub-bullet of the current rule; its "Context requirement" sub-bullet becomes: WHEN selected
   bundles have no context sources, the block MUST state that no automatic bundle context load is required. Mixed
   selections name only required bundles for loading, once per agent context and again after context loss. WHEN a
   selected skill of a bundle named in that context line sets `context_prerequisite = false`, the line MUST end with
   the sentence `A skill without a context prerequisite needs no load.`; the sentence MUST NOT appear otherwise, and
   never in the no-load-required form. An empty selection retains selection guidance.
   `packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`.

## Companion documents

Not Living Spec, kept in step by Development: `packages/devkit-docs/README.md` (the `docs:core` asset list) and
`guides/install/bundle-recommendations.md` (the `spec` row's list of what `docs:core` supplies) gain the
`orchestration` skill. The `devkit` bundle's `resource-kinds` instruction
(`packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/resource-kinds.md`), which tells bundle
authors to declare `invocation = "user"`, gains one line on `context_prerequisite = false` for a skill that needs
none of its bundle's context (an authoring asset: Development applies `agent-asset-writing`).

## Unaffected

- `CAP-DIST-agent-projections` beyond the drafts above: the projection matrix, `auto` invocation, subagents and host
  statuses are unchanged. `CAP-DIST-manifest-spec` beyond the drafts above: no guidance fragment is added and
  `invocation` is used as it is.
- `ARCH-08-2-resource-taxonomy`: it names the injected skill prerequisite and defers its scope to
  `CAP-DIST-context-and-playbooks` section 2, which the drafts above change; its "Bundle source files MUST NOT receive
  the prerequisite" line still holds. `ARCH-05-4-distribution-components` mentions invocation settings only in the
  template rendering order, which the switch does not change.
- `CAP-DLV-delivery-workflows` and `CAP-DLV-spec-bundles`: the wave rules are unchanged by this spec.
- Design, domain and operations: `DESIGN-spec-wave-execution` and `OPS-spec-wave-recovery` describe wave verification
  and recovery, which this spec leaves to `PROP-wave-verification-tiers`. Neither mentions delegation or
  parallel launch, as a search of both bodies confirms. `DOMAIN-bundle-selection-and-installation` names no individual
  skill, and one more skill in `docs:core` changes no selection or installation concept. No other design, domain or
  operations document covers agent guidance assets.
