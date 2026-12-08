---
id: PROP-orchestration-guidance
title: Orchestrator guidance for every installation
summary: Absorb the owner's /orchestrate stance (plan, delegate execution to parallel subagents with disjoint write scopes, keep conclusions) into always-on docs:core guidance that every devkit-docs installation gets and that spec and adaptive-dev cite as their base.
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-08
target_area: documents/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (bundles and dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - documents/
    - harness/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-orchestration-guidance] Orchestrator guidance for every installation

## 1. Background & Hypothesis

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

## 2. Technical Spike Questions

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

## 3. Proposed Design & Impact

Spike results (first Planning turn, worktree HEAD `48489abd8`; evidence `envelopes/scout-01.yaml`,
`envelopes/scout-02.yaml`, `MAT-orchestration-layer-map`):

- **Q1 (activation)**: always-on. The only channel in context on every turn and on every host is a guidance fragment
  in the root `AGENTS.md` block, capped at 300 bytes of list items per fragment. Constitutions and instructions load
  on demand. The fragments carry the stance itself and name no skill. Open sub-question `q1`: fragments that carry
  the stance (recommended) or a one-line fragment pointing to a docs instruction.
- **Q2 (home)**: `docs:core`, settled by the user (Planning decision 1). `docs` is auto-selected, and its `core`
  preset already owns the generic subagents.
- **Q3 (layering)**: mapped point by point in `MAT-orchestration-layer-map`. The spec layer covers all five points at
  write-scope and recovery level. It is weaker on feel: sequential defaults, coarse splits and verification kept with
  the orchestrator. Splitting granularity and between-wave verification belong to `PROP-wave-verification-tiers`.
  This proposal replaces only the generic restatements with a citation of the base stance, and keeps every spec
  addition.
- **Q4 (cost and limits)**: open as `q2`. Recommendation: state no limit and defer to the host's own agent-tool
  guidance, as `/orchestrate` does.
- **Q5 (hosts)**: no host branch. Every supported host reads the root `AGENTS.md` and has at least an emulated
  subagent route (`CAP-DIST-agent-projections`), so the stance needs no degradation clause.

Design:

- Two `docs:core` guidance fragments state the stance in devkit's words, without spec terms. Reference wording is
  measured at 233 and 285 bytes (`target-docs.md`). The second fragment ends with a scope sentence: a subagent
  follows its own assignment instead of orchestrating, so that the always-on stance never makes a leaf fan out again. They are registered as `kind = "guidance"` assets in the docs
  bundle manifest and the `core` preset.
- `spec-orchestrate`, `spec-delegate`, the `planning-worker` and `development-worker` contracts, the adaptive-dev
  constitution and the `adaptive-dev` skill cite the stance as their base instead of restating it
  (`MAT-orchestration-layer-map` §3). The implementer's "Do not delegate" stays as a leaf boundary.
- Living Spec: rule drafts in `target-docs.md` for `CAP-DOCS-document-model`, `CAP-HARN-agent-guidance` and
  `CAP-DLV-adaptive-development`. `PADR-orchestration-stance-in-docs-guidance` records the home and activation.
- Unchanged: the owner's personal `/orchestrate` skill outside the repository, gates, authority, integration,
  projections and host statuses, and the spec wave verification rules (owned by `PROP-wave-verification-tiers`).

### Sequencing with PROP-wave-verification-tiers

This proposal lands first so that the sibling's `spec-orchestrate` edits can cite the base stance. Neither proposal
rewrites the other's lines (`MAT-orchestration-layer-map` §4). If the sibling lands first, Development re-runs the restatement
scan on that base, so that the sibling's new lines also cite the base stance.

### Planning decisions

1. **Home reaches docs-only installations** (by: user): the guidance must help every installation that uses
   devkit-docs, not only devkit-spec. Its home and activation reach docs-only installations, spec and adaptive-dev
   cite it as their base, and the guidance itself uses no spec concept (Units, waves, envelopes). Q2 is narrowed to a
   home that ships with the docs bundle. This decision answers no recorded question, so it has no `answer` envelope.
2. **Finest-split wording** (moonshot divergence 8, adopted): the second fragment says "as finely as disjoint write
   scopes allow". This states the user's settled sizing rule in the stance itself.
3. **No host branch or degradation clause** (Q5): every supported host has a subagent route and reads the root
   `AGENTS.md`.
4. **Verification and split granularity stay with the sibling**: this proposal leaves `spec-orchestrate`'s
   between-wave verification paragraph and `CAP-DLV-delivery-workflows` rules 22 and 24 untouched.
5. **Challenger round 1 folded**: the stance is scoped to the agent that received the user's task; the spec citation
   rule forbids restating generic points while every spec addition stays; the docs rule applies only where the root
   guidance block is enabled; anchor phrases and the phrase "orchestrator stance" make wording and citations
   testable; Development re-runs the restatement scan on its own base.
6. **Moonshot pass**: `MAT-orchestration-guidance-moonshot` classifies 17 divergences. Two are raised (`q2`, `q3`)
   and one is adopted (decision 2).

## 4. Lifecycle & Retirement Criteria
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
