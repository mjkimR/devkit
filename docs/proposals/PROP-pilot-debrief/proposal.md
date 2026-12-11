---
id: PROP-pilot-debrief
title: Pilot Debrief Catalog Skill
summary: Add an opt-in pilot-debrief catalog bundle with an explicit user-invoked skill for optional lightweight session observation and thorough post-run debriefing across development approaches.
status: reviewing                       # draft | reviewing | accepted
created_at: 2026-12-11
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - docs/capabilities/delivery/
    - packages/devkit-catalog/src/devkit_catalog/
    - packages/devkit-catalog/pyproject.toml
    - packages/devkit-catalog/README.md
    - packages/devkit-catalog/tests/integration/bundles/
  excludes:
    - packages/devkit-docs/
    - packages/devkit-spec/
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-pilot-debrief] Pilot Debrief Catalog Skill

## 1. Background & Hypothesis

Routine feedback capture in `spec-feedback` is intentionally lightweight so it does not interrupt ordinary delivery work (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/SKILL.md:15-27`). In practice, autonomous capture focuses on clear blockers and can be suppressed by `FEEDBACK_POLICY`, while subtler pilot signals—ambiguous instructions resolved by guess, silent workarounds, skipped or mis-triggered skills, repeated user corrections, and unnecessary exploration—are either never recorded or lost after long sessions and context compaction.

Moreover, pilot runs and troubled-session debriefs are not limited to SDD projects: they are equally useful under `adaptive-dev` or standalone `devkit-docs` setups, so this capability should not live inside `devkit-spec` or the auto-selected `devkit-docs` bundle (`packages/devkit-docs/README.md:1-35`). `devkit-catalog` already hosts opt-in, content-only bundles with `invocation = "user"` skills (`packages/devkit-catalog/README.md:1-16`), which give direct slash-command discoverability in agent UIs while projecting `disable-model-invocation: true` in Claude Code and `policy.allow_implicit_invocation: false` in Codex (`docs/capabilities/distribution/CAP-DIST-agent-projections.md:55-61`).

**Hypothesis**: Shipping an opt-in `pilot-debrief` bundle in `devkit-catalog` with a single `invocation = "user"` skill (`/pilot-debrief`) that supports (1) an optional lightweight session-start observation mode and (2) a structured post-run debrief will capture high-signal workflow friction during pilots and complex sessions without distorting normal agent behavior or adding always-loaded guidance to unrelated projects.

## 2. Technical Spike Questions

- **Q1 (Observation log location and lifecycle)**: When `/pilot-debrief start` is enabled at session start, where should the append-only 1-line observation log live (in-conversation only, an ignored transient file under `.devkit/transient/`, or `devkit docs remarks`), and how is it cleaned up or retained after debriefing so it never pollutes committed diffs?
- **Q2 (Observer-effect guardrail)**: What exact minimal instruction keeps `/pilot-debrief start` from making the agent overly cautious during a pilot (which would hide real user-facing failures), while still preventing silent workarounds from going unrecorded?
- **Q3 (Output routing across development approaches)**: How should the final debrief findings route when `spec-feedback` is installed (SDD) versus when `devkit-spec` is absent (`adaptive-dev` or plain repos)—e.g., conversation report by default, optional `FB-*` creation via `spec-feedback`, or optional retained material under `docs/materials/`?
- **Q4 (Independent critique delegation)**: Should the post-run debrief stay inline by default with optional read-only delegation (e.g., `role-worker` or `reviewer` from `docs:core`, following `packages/devkit-catalog/README.md:25-27`), or remain strictly inline to avoid extra token cost and context loss?
- **Q5 (Subcommand ergonomics and scope)**: Should `/pilot-debrief` distinguish explicit modes (`start` vs default/post-run debrief) via arguments or detect whether an observation log is already active in the session, and should it cover general troubled sessions as well as formal pilots?

## 3. Proposed Design & Impact

### Bundle and Skill Placement
- Add an opt-in content-only bundle `pilot-debrief` under `packages/devkit-catalog/src/devkit_catalog/pilot_debrief/bundle/` and register it under `[project.entry-points."devkit.bundles"]` in `packages/devkit-catalog/pyproject.toml:10-17`.
- Declare one `invocation = "user"` skill (`pilot-debrief`) with `context_prerequisite = false` (no auto-select, no always-loaded guidance pointer, no new Python CLI commands).
- Document the capability under `docs/capabilities/delivery/` and update `packages/devkit-catalog/README.md` with bundle registration and usage notes.

### Two-Phase Skill Flow
1. **Optional Session-Start Mode (`/pilot-debrief start [focus]`)**:
   - Optionally fixes 2–3 pilot hypotheses or focus areas to test.
   - Keeps normal execution behavior unchanged to avoid observer effect, except for logging 1-line entries whenever a guess, silent workaround, instruction ambiguity, or unexpected tool/workflow friction occurs.
   - Defers formal `FB-*` creation until the debrief phase so in-flight work is not fragmented by noisy individual files.
2. **Core Post-Run Debrief (`/pilot-debrief` or `/pilot-debrief finish`)**:
   - Works both after `start` (using the accumulated observation log) and standalone at the end of any session started without `start`.
   - Audits the session timeline, accumulated observations, `git diff`, and verification outcomes across four fixed lenses: (1) skill/rule/protocol adherence and misinterpretation, (2) silent workarounds and blockers, (3) user-correction points, and (4) avoidable exploration or round-trip overhead.
   - Groups findings by root cause and proposes concrete dispositions: `spec-feedback` (`FB-*`) items when available, direct fix candidates, or one-off dismissals—never mutating code or committing without explicit user authority.

### Non-Goals
- Replacing routine `spec-feedback` capture or workflow `collect-feedback` envelopes (`packages/devkit-spec/`).
- Adding new Python CLI commands, hooks, or auto-selected guidance in `devkit-docs` or `devkit-dist`.
- Automatically modifying repository files or committing debrief outputs without user confirmation.

## 4. Lifecycle & Retirement Criteria
<!--
- Preliminary decisions: devkit spec proposal padr pilot-debrief "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept-plan pilot-debrief --by user --mode accept_only, run from the base
  checkout, records gate:plan-accept and status: accepted and merges the Planning branch; an eligible draft may
  instead be accepted with devkit spec proposal accept pilot-debrief --by user --direct --note on the base, without Planning.
  Development starts with devkit spec proposal handoff pilot-debrief.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-pilot-debrief --discard deletes the Planning branch unmerged.
-->
