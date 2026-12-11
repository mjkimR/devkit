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
    - packages/devkit-catalog/tests/e2e/bundles/
    - docs/usecases/delivery/
    - docs/architecture/ARCH-05-2-components.md
    - guides/install/bundle-recommendations.md
    - .devkit/architecture.toml
    - tests/e2e/smoke.sh
  excludes:
    - packages/devkit-docs/
    - packages/devkit-spec/
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-pilot-debrief] Pilot Debrief Catalog Skill

## 1. Background & Hypothesis

`spec-feedback` records one observation per file, tells the agent to fix ordinary defects instead of recording them,
and lets `FEEDBACK_POLICY` limit capture to requested-only
(`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/SKILL.md:12-22`). In practice,
autonomous capture focuses on clear blockers, while subtler pilot signals (ambiguous instructions resolved by guess,
silent workarounds, skipped or mis-triggered skills, repeated user corrections and unnecessary exploration) are never
recorded or are lost after long sessions and context compaction.

Pilot runs and troubled-session debriefs are not limited to SDD projects: devkit-adaptive ships no feedback or
retrospective channel, and a catalog skill cannot assume devkit-spec is installed, so this capability belongs in
neither `devkit-spec` nor the auto-selected `docs` bundle (`packages/devkit-docs/README.md:19-35`). `devkit-catalog`
already hosts opt-in, content-only bundles with `invocation = "user"` skills (`packages/devkit-catalog/README.md:3-15`),
projected with `disable-model-invocation: true` in Claude Code and `policy.allow_implicit_invocation: false` for
`.agents/skills` hosts (`docs/capabilities/distribution/CAP-DIST-agent-projections.md:55-61`).

**Hypothesis**: Shipping an opt-in `pilot-debrief` bundle in `devkit-catalog` with a single `invocation = "user"`
skill (`/pilot-debrief`) that supports (1) an optional lightweight session-start observation mode and (2) a
structured post-run debrief will capture high-signal workflow friction during pilots and complex sessions with
minimal added agent behavior and no always-loaded guidance in unrelated projects.

## 2. Technical Spike Questions

Answers settled in Planning turn 1 (evidence: `materials/20261211-pilot-debrief-planning-evidence.md`; moonshot:
`materials/20261211-pilot-debrief-moonshot.md`).

- **Q1 (Observation log location and lifecycle)**: one append-only Markdown log per `start` in a collision-free run
  directory under `.devkit/transient/pilot-debrief/`, written only after Git reports the path ignored; otherwise the
  log stays in conversation. The skill never stages, deletes or moves it; the debrief names its path for the user to
  remove. `devkit docs remarks` does not fit (it stores situational facts, not session logs). See PD-1.
- **Q2 (Observer-effect guardrail)**: one fixed instruction in start mode (PD-2).
- **Q3 (Output routing)**: conversation report first; each disposition needs the user's selection; selected feedback
  goes through `spec-feedback` when that skill is projected and the approach is `sdd`, and stays in the report or a
  user-named destination otherwise (PD-3).
- **Q4 (Independent critique delegation)**: strictly inline (PD-4).
- **Q5 (Subcommand ergonomics and scope)**: explicit `start [focus]` argument; the default invocation is the debrief;
  it covers formal pilots and any troubled session (PD-5).
- **Transcript evidence (q1 of the turn-1 question round, decided by the user)**: the debrief reads no host session
  transcript; it states compaction gaps instead (PD-9).

## 3. Proposed Design & Impact

### Bundle and Skill Placement

- Add an opt-in content-only bundle `pilot-debrief` under `packages/devkit-catalog/src/devkit_catalog/pilot_debrief/`
  (empty `__init__.py`, `bundle/bundle.toml` at the catalog version, default preset `core`), register it under
  `[project.entry-points."devkit.bundles"]` in `packages/devkit-catalog/pyproject.toml` and add `pilot_debrief` to the
  `devkit_catalog` `data_roots` in `.devkit/architecture.toml`.
- Declare one `invocation = "user"` skill `pilot-debrief`; its body opens with the explicit-only guard. The bundle
  adds no always-loaded guidance, subagent, Python command or hook, and no `context_prerequisite` asset.
- New Living Spec owners: CAP-DLV-pilot-debrief and UC-debrief-an-agent-session (drafted in `target-docs.md`);
  one line in `ARCH-05-2-components` beside the other catalog bundles; a row in
  `guides/install/bundle-recommendations.md`; the bundle table and a section in `packages/devkit-catalog/README.md`;
  the catalog bundle set asserted in `tests/e2e/smoke.sh`.

### Two-Phase Skill Flow

1. **Optional session-start mode (`/pilot-debrief start [focus]`)**:
   - Records up to three user-stated focus areas or hypotheses in the log header.
   - Gives the agent the PD-2 guardrail and the one-line entry triggers: a guess at an ambiguous instruction, a
     silent workaround, a skipped, abandoned or contradicted skill or rule, a user correction, unexpected tool or
     workflow friction, and a user-flagged moment (PD-6), written at the end of the turn or the next pause.
   - Tells the user the log location, that log writes may ask for permission, and the flag marker.
   - Ends when the debrief runs.
   - Creates no feedback item during the session.
2. **Post-run debrief (`/pilot-debrief`)**:
   - Works after `start` (reading the log) and standalone at the end of a session started without it.
   - Audits the session's visible history, the log when present, the working-tree diff and verification outcomes
     through four lenses: (1) skill, rule and protocol adherence and misinterpretation, (2) silent workarounds and
     blockers, (3) user-correction points, (4) avoidable exploration and round trips.
   - States the coverage limit whenever earlier turns were compacted, naming the last log entry when a log exists.
   - Groups findings by root cause and presents a triage summary first, then the evidence (PD-7), with a proposed
     disposition per group: feedback item, fix candidate (a wording or code change shown, never applied; implementation
     starts on a separate request through the project's workflow) or dismiss.
   - Changes no file other than the log, and commits nothing, beyond the feedback and dismissals the user selects.

### Planning Decisions

- **PD-1 Log place**: `.devkit/transient/pilot-debrief/<run>/` after an ignore check, conversation otherwise; the
  debrief never depends on the log alone. Driver: survive compaction without polluting diffs; precedent
  `CAP-DLV-deep-research` transient runs. Recorded in `PADR-pilot-debrief-conversation-first`.
- **PD-2 Guardrail**: start mode tells the agent to add no questions, caution, narration or confirmation because of
  the observation, and to batch its one-line entries at the end of a turn or the next pause instead of mid-step.
  Driver: observer effect named in the hypothesis; the claim is minimal added behavior, checked by review only
  (challenger-01 finding 4).
- **PD-3 Routing**: the report stays in conversation; on the user's selection, feedback items are recorded through
  the `spec-feedback` skill's own procedure (no second template) when that skill is projected and the configured
  approach is `sdd`; otherwise they stay in the report or go to a destination the user explicitly names, under that
  destination's format (adaptive development keeps no SDD records). Fix candidates are shown only. The debrief
  creates no proposal, spec, decision record, envelope or approval: it is not a lifecycle stage and must work
  without devkit-spec.
- **PD-4 Inline**: no subagent delegation. Driver: the session evidence lives only in the invoking agent's context,
  so a fresh child would audit the coordinator's summary, not independent evidence; this also avoids the
  `role-worker` dependency and the delegating-skill test tuple.
- **PD-5 Arguments**: explicit `start [focus]`; any other invocation debriefs. When the log path is no longer in
  context, the debrief lists run directories under `.devkit/transient/pilot-debrief/` and asks the user to pick one
  if more than one could belong to the session.
- **PD-6 User-flagged moments** (from the moonshot return): start mode tells the user they may mark a moment with a
  short marker; the agent logs it as a user-flagged entry and otherwise ignores it.
- **PD-7 Triage first** (from the moonshot return): the report leads with the root-cause groups and dispositions,
  evidence after.
- **PD-8 Privacy**: log entries and findings cite evidence by pointer and short paraphrase and never record secrets,
  credentials or personal data.
- **PD-9 No transcript reading** (user decision on q1): the debrief reads no host session transcript file, even one
  the user names; its evidence is the visible session, the observation log, the working-tree diff and verification
  outcomes, and it states any compaction gap (rule draft **Stated coverage**). Recorded in
  `PADR-pilot-debrief-conversation-first`.

### Non-Goals

- Replacing routine `spec-feedback` capture or workflow `collect-feedback` envelopes (`packages/devkit-spec/`).
- Adding Python CLI commands, hooks, subagents or auto-selected guidance in `devkit-docs` or `devkit-dist`.
- Modifying repository files, creating lifecycle artifacts or committing debrief output without the user's
  explicit selection.
- Reading host session transcript files (PD-9).
- Cross-session pattern mining, counterfactual replay and pre-registered predictions (moonshot B, D, F).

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
