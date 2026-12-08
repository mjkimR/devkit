---
id: PROP-orchestration-guidance-target
title: Living Spec targets for the orchestrator guidance
proposal: PROP-orchestration-guidance
status: draft
created_at: 2026-12-08
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
---

# Living Spec targets for `PROP-orchestration-guidance`

These drafts apply the user's settled decisions (`proposal.md` Planning decisions and `envelopes/answer-01.yaml`):
`PADR-orchestration-stance-as-docs-skill`, `MAT-orchestration-layer-map` and `MAT-orchestration-guidance-moonshot`.

## CAP-DOCS-document-model

Non-rule change in "Document asset distribution": the list of what `docs:core` owns gains "the model-invocable
`orchestration` skill" after "the docs-pointer". The rules follow the existing **Doc-writer route** rule.

1. **Orchestration skill**: [planned] WHEN a project syncs the `docs` bundle's `core` preset, devkit MUST project the
   `orchestration` skill with `auto` invocation for each selected agent, with or without the `spec` or `adaptive-dev`
   bundle, and MUST add no line for it to the root `AGENTS.md` guidance block.
   `packages/devkit-docs/tests/integration/bundles/docs/`.
2. **Orchestration skill wording**: [planned] The `orchestration` skill MUST name no other skill and use no spec term
   (Unit, wave, envelope). Its body MUST contain these anchor phrases: "keep the plan and decisions", "delegate
   exploration, edits, tests, research and review to subagents", "launch independent tasks together", "conclusions,
   not file dumps", "as finely as disjoint write scopes allow", "never share a file to modify" and "wait for its
   result". Its description MUST name large or multi-part work and the user's request to orchestrate as its triggers.
   `packages/devkit-docs/tests/integration/bundles/docs/`.
3. **Orchestration skill scope**: [planned] The `orchestration` skill MUST direct the agent that received the user's
   task to orchestrate, a subagent whose own contract or assignment lets it delegate to orchestrate within that
   contract's limits, and every other subagent to do its assignment itself without starting subagents. It MUST
   contain the anchor phrases "If you received the user's task" and "do your assignment yourself".
   `packages/devkit-docs/tests/integration/bundles/docs/`.

Reference wording for Development (Development may tune other words but keeps the anchor phrases of the
**Orchestration skill wording** and **Orchestration skill scope** drafts):

```markdown
---
name: orchestration
description: Run large or multi-part work as an orchestrator that plans, delegates execution to parallel subagents and keeps their conclusions. Use when a task splits into independent parts, or when the user asks to orchestrate.
---

# Orchestration

Orchestrate the current task. Text after an explicit invocation is the task.

## Who orchestrates

- If you received the user's task, orchestrate it.
- If you are a subagent whose contract or assignment lets you delegate, orchestrate within that contract's limits on depth, scope and records.
- Otherwise, do your assignment yourself and report back instead of starting subagents.

## Stance

- Keep the plan and decisions; delegate exploration, edits, tests, research and review to subagents.
- Launch independent tasks together; serialize only where a task needs another's output.
- Take back conclusions, not file dumps: your context holds the whole picture.
- Split delegated work as finely as disjoint write scopes allow. Concurrent subagents never share a file to modify; run overlapping tasks in sequence.
- Once a task is delegated, wait for its result instead of redoing it.
```

Registration: one `[[assets]]` entry `id = "orchestration"`, `kind = "skill"`, `source = "skills/orchestration"` in
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, added to `[presets.core]`, with no
`invocation` key or `invocation = "auto"`. The source ships no `agents/openai.yaml` and no native invocation key
(`CAP-DIST-manifest-spec` refuses one).

Host projection, with no rule change (`CAP-DIST-agent-projections` projection matrix and **Skill invocation**):

| Agent | Destination | Invocation |
| --- | --- | --- |
| `claude-code` | `.claude/skills/orchestration/` | model-invocable (no `disable-model-invocation`); the user runs `/orchestration` |
| `codex` | `.agents/skills/orchestration/` (shared) | implicit invocation allowed (no `agents/openai.yaml` policy); the user runs `$orchestration` |
| `antigravity` | `.agents/skills/orchestration/` (shared, one copy) | no native setting; follows the description and body |

Because the `docs` bundle has a constitution, sync prefixes the projected skill with the `devkit get-context docs`
prerequisite (`CAP-DIST-agent-projections`, **Skill context prerequisite**). The source stays without it.

The entrypoints gain `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/skills/orchestration/`.

## CAP-HARN-agent-guidance

New rule appended to section 3 ("Business Rules & Policies"). The **One pointer in `AGENTS.md`** rule is unchanged:
the skill adds no root guidance line.

1. **Orchestration skill as base**: [planned] The `spec-orchestrate` and `spec-delegate` skills and the
   `planning-worker` and `development-worker` contracts MUST name the `docs` bundle's `orchestration` skill (the
   **Orchestration skill** draft for `CAP-DOCS-document-model`) as their base stance for delegation, parallel launch,
   conclusion returns, disjoint write scopes and waiting for delegated results, and MUST NOT restate those generic
   points. Every spec-layer addition stays, for example literal write scopes, overlap and union checks, snapshot
   pairs, writer attribution, the wave journal, envelopes, the Tier A/B/C boundaries, sync-output admission, the
   emergency commit, the git-operator split, the delegation depth limit, leaf no-delegation lines and independence
   checks on actual ranges.
   `packages/devkit-spec/tests/integration/bundles/spec/`.

The worker contracts' citation keeps their delegation inside the existing Host → worker → leaf depth limit. A worker
that decomposes a large activity into leaves stays allowed where its contract already allows delegation. This
proposal leaves the between-wave verification paragraph of `spec-orchestrate` and `CAP-DLV-delivery-workflows`
rules 22 and 24 to `PROP-wave-verification-tiers`.

`MAT-orchestration-layer-map` §3, items 1-4, lists the restatements found at HEAD `48489abd8`. Development re-runs the
scan for generic restatements on its own base, so that lines a landed `PROP-wave-verification-tiers` added are
covered too.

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

## Companion documents

Not Living Spec, kept in step by Development: `packages/devkit-docs/README.md` (the `docs:core` asset list) and
`guides/install/bundle-recommendations.md` (the `spec` row's list of what `docs:core` supplies) gain the
`orchestration` skill.

## Unaffected

- `CAP-DIST-agent-projections`: no projection rule, subagent or host status changes. The skill uses the existing skill
  projection matrix, `auto` invocation and the context prerequisite as they are.
- `CAP-DIST-manifest-spec`: the `skill` asset kind and the `invocation` field are used as they are. No guidance
  fragment is added.
- `CAP-DLV-delivery-workflows` and `CAP-DLV-spec-bundles`: the wave rules are unchanged by this proposal.
- Design, domain and operations: `DESIGN-spec-wave-execution` and `OPS-spec-wave-recovery` describe wave verification
  and recovery, which this proposal leaves to `PROP-wave-verification-tiers`. Neither mentions delegation or
  parallel launch, as a search of both bodies confirms. `DOMAIN-bundle-selection-and-installation` names no individual
  skill, and one more skill in `docs:core` changes no selection or installation concept. No other design, domain or
  operations document covers agent guidance assets.
