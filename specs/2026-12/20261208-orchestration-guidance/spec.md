---
id: SPEC-orchestration-guidance
title: Orchestrator guidance for every installation
summary: Absorb the owner's /orchestrate stance (plan, delegate execution to parallel subagents with disjoint write scopes, keep conclusions) into a model-invocable docs:core skill that every devkit-docs installation gets and that spec and adaptive-dev cite as their base.
status: planned
created: 2026-12-08
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-orchestration-guidance] Orchestrator guidance for every installation

## 1. Problem Statement & Motivation

Handed off from proposal PROP-orchestration-guidance on 2026-12-08.
- **Preserved Materials**: `docs/materials/2026-12/20261208-orchestration-guidance`
- Target Docs Blueprint: `PROP-orchestration-guidance-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

The owner uses a personal, explicitly invoked `/orchestrate` skill and rates it highly. Its source lives in the
sibling `setup-scripts` repository of the same workbench, at `../setup-scripts/modules/agents/skills/orchestrate/`
relative to this repository's root (`SKILL.md`, `meta.yaml`, `agents/openai.yaml`); read it from there in Planning. In repositories without devkit it carried most work end to end. Its whole
contract is five lines of stance, quoted here as the reference input:

- **Delegate the execution.** Hand the hands-on work to subagents: for example, exploring the codebase,
  implementing changes, running tests, researching, or reviewing. Keep the plan and the decisions yourself.
- **Keep your context lean.** Your context is the scarce resource that holds the whole picture. Receive conclusions
  from subagents, not file dumps.
- **Parallelize independent tasks.** Launch them together rather than one at a time. Serialize only where a task
  needs another's output.
- **Avoid conflicts.** Never give two concurrent subagents overlapping files to modify. Split write scopes cleanly,
  or run those tasks sequentially.
- **Do not duplicate.** Once a task is delegated, wait for its result instead of doing the same work yourself.

devkit's own orchestration (`spec-orchestrate` units, "Waves within one activity", `spec-delegate` payloads) is
safety-complete but heavier, and in this repository's first wave runs (SPEC-code-cleanup, SPEC-viewer-reduction,
2026-12) it split less aggressively and kept verification with the orchestrator, so the owner experienced it as less
parallel than `/orchestrate` (see PROP-wave-verification-tiers for the spec-side splitting and verification
changes). Outside `sdd` (adaptive-dev, session work, repositories that install only `docs`) devkit offers no
orchestrator stance at all.

Hypothesis: one shared, lightweight orchestrator guidance, shipped where every installation gets it and referenced by
the spec procedures as their base, raises delegation and parallelism everywhere without weakening the spec safety
procedures, which stay as the stricter layer for writing leaves inside a Unit.

Agreed direction (user): absorb `/orchestrate` into devkit carefully, so its feel (aggressive parallel
delegation, lean Host context, conclusions not dumps) survives; the owner expects a large satisfaction gain.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Orchestrator guidance for every installation so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- **Q1 (activation)**: always-on Host guidance (a guidance fragment in the managed `AGENTS.md` block or a core
  instruction), an explicitly invoked skill as today, or always-on for large work with a threshold? `/orchestrate`
  is explicit-only today; the owner's rule is that explicit-only skills are never suggested by other guidance, so an
  always-on form must be a stance, not a pointer to a skill.
- **Q2 (home)**: `docs` bundle (present in every development installation, already owns the generic `implementer`,
  `reviewer`, `scout`, `role-worker` and `moonshot` subagents) versus `harness`; and how `spec-orchestrate` and
  `spec-delegate` reference it as their base instead of restating it.
- **Q3 (layering)**: which `/orchestrate` points the spec waves procedure already covers, which it contradicts in
  practice (verification kept with the orchestrator; coarse splits), and what the spec layer adds on top (literal
  scopes, attribution, handoff journal). Produce a point-by-point map before writing text.
- **Q4 (cost and limits)**: should the guidance state when not to fan out (a handful of tool calls, a lookup with a
  known target), so the lean-context rule does not turn every small step into a subagent? The host's own agent tool
  guidance already warns about this; decide whether to defer to it.
- **Q5 (hosts)**: Codex and Antigravity projections: how the stance maps to hosts without native subagents
  (`hosts` statuses in `CAP-DIST-agent-projections`).

### 3. Proposed Design & Impact

Spike results (first Planning turn, worktree HEAD `48489abd8`; evidence historical Git `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/envelopes/scout-01.yaml`,
historical Git `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/envelopes/scout-02.yaml`, `MAT-orchestration-layer-map`), folded with the user's answers in the second turn
(historical Git `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/envelopes/answer-01.yaml`), and the third turn's answer (historical Git `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/envelopes/answer-02.yaml`):

- **Q1 (activation)**: a model-invocable skill (`q1`, decided by the user). The root `AGENTS.md` gets no fragment:
  every subagent reads it too, so any stance text there multiplies context cost across all agents while only the
  orchestrating agent needs it. The skill's one-line description lets the main agent load it for large or multi-part
  work, and the user may invoke it directly.
- **Q2 (home)**: the `docs` bundle's `core` preset, settled by the user (Planning decision 1 and `q1`). `docs` is
  auto-selected, and `core` already owns the generic subagents. The skill is the bundle's first skill asset.
- **Q3 (layering)**: mapped point by point in `MAT-orchestration-layer-map`. The spec layer covers all five points at
  write-scope and recovery level. It is weaker on feel: sequential defaults, coarse splits and verification kept with
  the orchestrator. Split granularity and between-wave verification belong to `PROP-wave-verification-tiers`, and
  this proposal adds no parallelism floor (`q3`). It replaces only the generic restatements with a citation of the
  skill, and keeps every spec addition.
- **Q4 (cost and limits)**: no when-not-to-delegate line (`q2`). Proportionality is left to the host's own
  agent-tool guidance, as in `/orchestrate`.
- **Q5 (hosts)**: no host branch. The skill uses the existing skill projection on all three hosts
  (`CAP-DIST-agent-projections`): `.claude/skills/orchestration/` for Claude Code and the shared
  `.agents/skills/orchestration/` for Codex and Antigravity. `auto` invocation writes no native explicit-only setting,
  so Claude Code and Codex may invoke it implicitly, and Antigravity follows its description and body. Every host has
  at least an emulated subagent route, so the stance needs no degradation clause.

Design:

- The `docs:core` preset ships the `orchestration` skill (`auto` invocation). Its body states the five-point stance in
  devkit's words with no spec concepts and no other skill name, using the anchor phrases of the
  **Orchestration skill wording** draft (`target-docs.md`, with reference wording).
- A "Who orchestrates" section, before the stance, guards against a subagent turning into an orchestrator by
  mistake: an agent another agent started follows its assignment and contract, delegates only where they allow it,
  orchestrates only when they make it split and dispatch work (for example spec's `development-worker` running waves,
  within the existing Host → worker → leaf depth limit), and keeps their limits over the stance. `role-worker`'s
  allowance to delegate independent work stays and does not make it an orchestrator. An agent working with the user
  directly orchestrates. Self-decomposition of a large task by a worker whose contract allows it stays allowed.
- `spec-orchestrate`, `spec-delegate`, the `planning-worker` and `development-worker` contracts, the adaptive-dev
  constitution and the `adaptive-dev` skill name the `orchestration` skill as their base stance instead of restating
  it (`MAT-orchestration-layer-map` §3). The spec files cite its managed path, because the worker contracts load
  skills by path, and state that their own sequencing, scope and delegation rules bind over it. Citing a model-invocable skill is allowed; the rule against suggesting
  explicit-only skills does not apply. The implementer's "Do not delegate" stays as a leaf boundary.
- The skill loads without the docs context (`q4`): a generic per-skill manifest switch, `context_prerequisite = false`
  on a `skill` asset, makes sync omit the context-loading prerequisite from that skill's managed and projected copies.
  Only the `orchestration` skill sets it now. When a selected skill of a bundle named in the root `AGENTS.md` block's
  context line sets the switch, that line ends with one generic sentence, `A skill without a context prerequisite needs no load.`, so the root rule to load
  `docs` before using its assets does not undo the switch. `ADR-skill-context-prerequisite-switch` records it.
- The skill is named `orchestration`, not `orchestrate`, so it does not collide with the owner's personal
  `/orchestrate` skill in user scope.
- Living Spec: rule drafts in `target-docs.md` for `CAP-DOCS-document-model`, `CAP-HARN-agent-guidance`,
  `CAP-DLV-adaptive-development`, `CAP-DIST-manifest-spec`, `CAP-DIST-agent-projections` and
  `CAP-DIST-workspace-ownership`, and a non-rule change to `CAP-DIST-context-and-playbooks`. `ADR-orchestration-stance-as-docs-skill`
  records the home and activation, `ADR-skill-context-prerequisite-switch` the switch.
- Unchanged: the root `AGENTS.md` block apart from the generic opt-out sentence, the owner's personal `/orchestrate`
  skill outside the repository, gates, authority, integration, the projection matrix, invocation handling and host
  statuses, and the spec wave verification rules (owned by `PROP-wave-verification-tiers`).

#### Development change list

- `devkit-docs`: `skills/orchestration/SKILL.md` and its `bundle.toml` entry (`[presets.core]`,
  `context_prerequisite = false`) under `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`; tests under
  `packages/devkit-docs/tests/integration/bundles/docs/` (registration, no `DEVKIT:CONTEXT` block in the managed and
  projected copies, anchor phrases, no other skill id or spec term, `skills` in the marker scan).
- `devkit-dist`, all inside the `distribution` feature:
  `features/distribution/services/bundles/manifest.py` (`Asset` gains `context_prerequisite: bool = True`; the asset
  parser accepts the key on skills only and as a boolean, else `BundleError`);
  `features/distribution/services/installation/inventory.py` (the context file set skips a skill whose asset sets it
  to `false`, and the inventory records that a skill opted out);
  `features/distribution/services/installation/guidance_block.py` and its caller in
  `features/distribution/usecases/sync.py` (the opt-out sentence). Tests in
  `packages/devkit-dist/tests/integration/features/distribution/` (`test_skill_invocation.py` for the manifest
  validation; `test_guidance_block.py` for the managed and projected copies, a same-bundle sibling skill
  keeping the prerequisite, and the block sentence with and without an opted-out skill). The `devkit` bundle's
  `resource-kinds` instruction gains the bundle-author line.
- `devkit-spec` and `devkit-adaptive`: the citations of the **Orchestration skill as base** and
  **Coordinator-led delegation** drafts, with their tests.
- Companion documents and the Living Spec drafts of `target-docs.md`.

Feature edges: no new cross-feature edge. The switch is parsed, applied and rendered inside
`devkit_dist.features.distribution` (manifest, inventory, guidance block and sync), whose existing edges to `host`,
`project` and `search` are not needed for it; the receipt model in `devkit_dist.features.project` is not changed,
because the switch lives in the managed `bundle.toml` copy and the deployed bytes. The `docs`, `spec` and `adaptive`
changes are bundle data and tests.

#### Sequencing with PROP-wave-verification-tiers

This proposal lands first so that the sibling's `spec-orchestrate` edits can cite the skill. Neither proposal
rewrites the other's lines (`MAT-orchestration-layer-map` §4). If the sibling lands first, Development re-runs the
restatement scan on that base, so that the sibling's new lines also cite the skill.

#### Planning decisions

1. **Home reaches docs-only installations** (by: user): the guidance must help every installation that uses
   devkit-docs, not only devkit-spec. Its home reaches docs-only installations, spec and adaptive-dev cite it as their
   base, and the guidance itself uses no spec concept (Units, waves, envelopes). This decision answers no recorded
   question, so it has no `answer` envelope.
2. **Finest-split wording** (moonshot divergence 8, adopted): the skill says "as finely as disjoint write scopes
   allow". This states the user's settled sizing rule in the stance itself.
3. **No host branch or degradation clause** (Q5): every supported host projects skills and has a subagent route.
4. **Verification and split granularity stay with the sibling**: this proposal leaves `spec-orchestrate`'s
   between-wave verification paragraph and `CAP-DLV-delivery-workflows` rules 22 and 24 untouched.
5. **Challenger round 1 folded**: the stance is scoped to the agent that received the user's task; the spec citation
   rule forbids restating generic points while every spec addition stays; anchor phrases and a named citation make
   wording and citations testable; Development re-runs the restatement scan on its own base. The guidance-block
   condition of finding 3 no longer applies, because no fragment ships.
6. **Moonshot pass**: `MAT-orchestration-guidance-moonshot` classifies 17 divergences. Two were raised (`q2`, `q3`);
   the user adopted neither. One was adopted directly (decision 2).
7. **Skill, not guidance fragment** (`q1`, by: user): the stance ships as the model-invocable `orchestration` skill in
   `docs:core`. The guidance-fragment design, its 300-byte budget and the first turn's guidance-fragment PADR are
   withdrawn; `ADR-orchestration-stance-as-docs-skill` replaces that PADR.
8. **No limit line** (`q2`, by: user): proportionality is left to the host's agent-tool guidance.
9. **No parallelism floor** (`q3`, by: user): current spec rules stay; split granularity stays with
   `PROP-wave-verification-tiers`.
10. **Subagent guard without a ban on worker decomposition** (`q1` constraint): the skill's scope section lets a
    subagent orchestrate only where its contract or assignment already allows delegation, and keeps that allowance.
11. **Skill name `orchestration`**: distinct from the personal `/orchestrate`, so both coexist without shadowing.
12. **Skill context switch** (`q4`, by: user): a generic per-skill manifest switch omits the context prerequisite,
    and only the `orchestration` skill sets it now, so loading the skill no longer loads about 7 KB of docs context.
    The scope grows to the distribution package (`owns` gains `distribution/`, `size` M to L); `dev_effort` stays
    `medium`, because the code change is local to one feature and follows the existing `invocation` field.
13. **Challenger round 2 folded**: the scope section comes first and keys on "If another agent started you"; only a
    contract or assignment that makes an agent split and dispatch work makes it an orchestrator, and its limits bind
    over the stance; spec cites the skill by managed path with a precedence sentence; the turn-end wait and
    sequential checklists stay as spec additions; tests cover the citation, the absence of restatements and the
    skill body. Finding 7 is question `q4`, settled by historical Git `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/envelopes/answer-02.yaml` (decision 12).
14. **Opt-out sentence in the root block** (consequence of `q4`): the root rule to load each context bundle before
    using its assets would make an agent load `docs` for the opted-out skill anyway, so the block adds one generic
    sentence only when a selected skill of a bundle named in its context line opts out, and never to the
    no-load-required form. It names no skill and carries no stance text, so it does not
    reopen `q1`. The field is named `context_prerequisite`, after the prerequisite it switches off, to stay distinct
    from the manifest's `context_documents`.
15. **Challenger round 3 folded**: one trigger for the root-block sentence everywhere, the change to
    `CAP-DIST-workspace-ownership` rule 6 written as a Replaces draft, and one test file for the manifest switch.

### 4. Lifecycle & Retirement Criteria

<!--
- Preliminary decisions: devkit spec proposal padr orchestration-guidance "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept orchestration-guidance --by user records gate:plan-accept and status:
  accepted, then the Planning branch is merged; an eligible draft may instead be accepted with --direct on the base,
  without Planning. Development starts with devkit spec proposal handoff orchestration-guidance.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-orchestration-guidance --discard deletes the Planning branch unmerged.
-->

