---
id: PROP-orchestration-guidance
title: Orchestrator guidance for every installation
summary: Absorb the owner's /orchestrate practice (plan, delegate execution to parallel subagents with disjoint write scopes, keep conclusions) into devkit as shared orchestrator guidance that spec, adaptive-dev and plain sessions all use.
status: reviewing                       # draft | reviewing | accepted
created_at: 2026-12-08
target_area: harness/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (bundles and dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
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

Agreed direction (user, 2026-12-08): absorb `/orchestrate` into devkit carefully, so its feel (aggressive parallel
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

- A short orchestrator guidance asset (five to ten lines, `/orchestrate`'s stance in devkit's words) in the bundle
  Q2 picks, with the activation Q1 picks; registered and projected like the bundle's other assets.
- `spec-orchestrate` and `spec-delegate` (and the `development-worker` contract) cite it as the base stance and keep
  only what the spec layer adds.
- Living Spec: `CAP-HARN-agent-guidance` (or the capability Q2's home owns) gains the guidance; `CAP-DIST-agent-
  projections` if a projection or host status changes; a new ADR records the absorption and activation choice.
- Planning runs a `moonshot` pass (medium effort) and should compare with PROP-wave-verification-tiers so the two
  land in a coherent order (this one first if the spec procedures are to cite it).
- Unchanged: the owner's personal `/orchestrate` skill outside the repository; gates, authority and integration.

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
