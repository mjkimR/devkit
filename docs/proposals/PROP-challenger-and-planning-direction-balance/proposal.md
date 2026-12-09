---
id: PROP-challenger-and-planning-direction-balance
title: Overhaul Challenger and Balance Planning Direction Criteria
summary: "Overhauls the Challenger role from a minimal-diff brake into a bidirectional architectural critic and adds explicit trajectory, reversibility and supersession criteria across proposal Planning, ADR writing and pre-proposal discovery."
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-09
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - capabilities/delivery/
    - capabilities/harness/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/
    - packages/devkit-spec/tests/integration/bundles/spec/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/
    - packages/devkit-docs/tests/integration/bundles/docs/
    - packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/
    - packages/devkit-catalog/tests/integration/bundles/
  excludes:
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md
    - packages/devkit-spec/src/devkit_spec/features/
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-challenger-and-planning-direction-balance] Overhaul Challenger and Balance Planning Direction Criteria

This draft captures a Backlog proposal (2026-12-09) to rebalance directional judgment across Planning criticism,
divergence routing, ADR authoring and pre-proposal discovery. Every checklist wording, severity calibration, rubric
axis and capability-rule update below remains open until Planning settles the spike questions and records any PADRs.
The advisory estimate is `size: M` (one wave): once Planning settles the shared taxonomy, source edits across the
`spec`, `docs` and `deep-research` bundles and their integration tests are path-disjoint and can run as parallel leaves
in one wave, followed by orchestrator `uv run devkit sync` projection updates and Living Spec reconciliation across
`capabilities/delivery/` and `capabilities/harness/` (revise to `L` only if Planning introduces a second dependent wave
such as splitting `review-loop.md` references or adding a new mechanical rule).

## 1. Background & Hypothesis

### 1.1 Structural status-quo and short-term minimal-diff bias in current guidance

Proposal Planning is the stage where devkit settles direction before implementation (`CAP-DLV-proposal-planning` §1).
An audit of the current bundle guidance shows that every formal gate and evaluation prompt in Planning and decision
authoring is asymmetrically tuned to protect the status quo and minimize immediate diff size, while leaving long-term
structural trajectory, reversibility and recurring maintenance cost unstated or informal:

1. **`challenger.md` acts as a one-way minimal-diff brake**:
   - Its purpose line frames the role solely around blocking or trimming work: *"Before implementation, find what
     would make a proposal, spec or design fail or unnecessary"*
     (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/challenger.md:8`).
   - Checklist item 1 tests only present-tense pain: *"1. **Necessity (YAGNI)**: which requirement forces this; what
     breaks today without it."* (`challenger.md:14`). A structural investment that prevents recurring drift or unlocks
     consumer-repo scaling, without something literally broken today, fails this check by construction.
   - Checklist item 2 and the recommendation rule both push toward the smallest immediate patch: *"2. **Simpler
     alternative**: an existing capability, rule or skill that covers it; a smaller change with the same acceptance"*
     (`challenger.md:15`), *"Recommend the smallest change that meets the agreed acceptance criteria"*
     (`challenger.md:23`), and *"the simpler alternative, when one exists, in `suggested_action`"* (`challenger.md:29`).
     Nothing asks Challenger to flag when the smallest tactical patch locks in a bad boundary, duplicates state or adds
     recurring maintenance cost.
2. **`review-loop.md` treats any ADR/CAP conflict as a blocking `P1` and binds the `necessity` lens to the one-way
   checklist**:
   - The Planning severity table defines `P1` as *"The design fails, or conflicts with an accepted ADR or capability"*
     (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md:62`). It does
     not distinguish an *unacknowledged contradiction* (a real defect) from an *explicitly declared supersession*
     backed by a PADR (`supersedes`) or a `Replaces` rule draft in `target-docs.md`. Because severity cannot be
     relabeled by the author (`review-loop.md:66`) and open `P1`s trigger bounded recovery or block `plan-accept`,
     proposing a deliberate architectural revision faces an automatic `P1` friction barrier.
   - Lens fan-out groups Challenger items 1, 2 and 6 under `necessity` (*"necessity against the project's guardrails,
     simpler alternatives, independent deliverability, choices the human has not made"*, `review-loop.md:100`), with no
     symmetric structural-health or trajectory check.
3. **`planning.md` pairs an informal `moonshot` filter against formal `challenger` gates and lacks a tradeoff
   escalation rule**:
   - Planning spawns `moonshot` at `medium`/`high` effort to counter rule inertia (`planning.md:29-30`,
     `ADR-brief-only-moonshot-subagent`), then routes divergences using the undefined predicate *"genuinely better"*
     (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md:31-34`, restated in
     `CAP-DLV-proposal-planning#divergence-routing` at `docs/capabilities/delivery/CAP-DLV-proposal-planning.md:284-289`).
   - Immediately afterward, the Planning design faces `challenger`, which has formal `P1`/`P2`/`P3` findings, mandatory
     `reverify` closure (`planning.md:37`), and `plan-accept` gate visibility. When a cleaner long-term alternative
     costs more immediate effort than a local patch, `planning.md` gives no rubric for judging *"genuinely better"*
     and no rule requiring the planner to escalate the short-term-effort vs. long-term-direction tradeoff to the user
     in Step 4 (`planning.md:41`) instead of quietly adopting the minimal diff.
   - On hosts where `moonshot` is `unsupported` (notably Antigravity,
     `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md:16-17`), `planning.md:29`
     requires skipping `moonshot` with a one-line reason and forbids writing its designs in the main session, leaving
     Planning with zero counter-anchoring mechanism against Challenger's minimal-diff pressure.
4. **`decision-writing.md` mandates the status-quo option without symmetric trajectory drivers**:
   - `Considered Options` explicitly requires *"Include keeping the current state when it was viable"*
     (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md:35-36`), and
     `Context & Problem Statement` emphasizes *"the current failure or cost"* (`decision-writing.md:32`), whereas
     `Decision Drivers` says only *"one line per criterion the options are judged by"* (`decision-writing.md:34`) with
     no guidance to weigh reversibility, structural coherence or recurring maintenance cost alongside immediate effort.
5. **Pre-proposal `discovery` lacks an explicit minimal-change vs. target-architecture contrast**:
   - `planning.md` does not run until a proposal enters Planning. During pre-proposal `/discovery`,
     `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/discovery/SKILL.md:30,33-36` asks for
     *"materially different plausible premises"* and `adoption/operating cost`, and
     `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/discovery/roles/idea-challenger.md:14-15`
     preserves unconventional premises, but neither prompts contrasting a minimal-change premise against a
     target-architecture premise or treating existing ADRs and zero current local instances as *revision cost /
     premise* rather than automatic disqualifiers.

### 1.2 Why a naive blanket fix backfires

Adding a single instruction to `planning.md` such as *"prefer long-term architectural direction over short-term
implementation effort"* would fail for three concrete reasons:

- **Over-engineering small proposals**: `classification.md:10` routes *"small work with an open direction"* to
  `proposal` depth (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/classification.md:10`),
  and `effort.md.jinja:13,20` runs low-controversy proposals at `planning_effort: low`. A blanket bias toward
  long-term rewrites would inflate small directional choices into unnecessary refactors.
- **Direct collision with unchanged `challenger.md` and `review-loop.md`**: Even if `planning.md` urged long-term
  thinking, Challenger would still run `challenger.md:14,15,23` ("what breaks today without it", "smallest change")
  and `review-loop.md:62` (`P1` on any ADR/CAP conflict), creating recurring friction or forcing authors to waive or
  argue past Challenger on every strategic change.
- **Missed upstream framing**: Architectural directions are often narrowed or discarded before Planning ever begins,
  during `/discovery` or initial ADR option framing, where `planning.md` is not in scope.

### 1.3 Core Hypothesis

Overhauling `challenger.md` from a one-way "minimal-diff / what-breaks-today" brake into a **bidirectional
architectural critic** — rejecting *both* ungrounded speculative complexity (YAGNI without a grounded driver) *and*
short-sighted tactical patches that lock in structural debt, duplicate ownership or create recurring maintenance cost
— and pairing it with explicit evaluation rubrics, declared-supersession severity rules and tradeoff-escalation
triggers across `planning.md`, `review-loop.md`, `effort.md.jinja`, `decision-writing.md` and `discovery` will:

- Keep small, localized proposals lean and free of speculative placeholders;
- Stop Challenger and `review-loop.md` from penalizing deliberate, well-grounded architectural revisions and PADR
  supersessions as automatic defects; and
- Ensure short-term-effort vs. long-term-direction tradeoffs surface explicitly to the user in Planning Step 4 rather
  than being resolved silently toward the status quo.

## 2. Technical Spike Questions

- **Q1 (Challenger Overhaul Structure)**: How should `challenger.md` restructure its six review items
  (`challenger.md:14-19`) and recommendation rule (`challenger.md:23,29`) so it tests *both* premature speculation
  (unbacked complexity/placeholders without a grounded driver) AND premature tactical patching (boundary lock-in,
  duplicated truth, recurring maintenance cost, consumer-repo scaling failure)? Should item 1 explicitly distinguish
  an *"unbacked placeholder"* from a *"grounded structural investment"* (backed by a stated driver, recurring failure
  pattern or upcoming contract), and how does that map cleanly onto the `feasibility` and `necessity` lens definitions
  in `review-loop.md:100` (which `test_review_fanout_guidance.py:41` asserts)?
- **Q2 (Declared Supersession vs. Accidental Contradiction in `review-loop.md`)**: How should `review-loop.md:62`
  recalibrate `P1` for Planning ADR/CAP conflicts so an *unacknowledged contradiction* remains a blocking `P1`, while
  an *explicitly declared supersession* (a PADR carrying `supersedes` or a `Replaces` rule draft in `target-docs.md`)
  is evaluated on supersession cost, migration/consumer risk, clause completeness and net complexity reduction — and
  raises a `Decision needed:` finding or `P2` specification gap rather than an automatic `P1` conflict? Given that
  `review-loop.md` is currently 11,998 bytes against the 12,288-byte budget enforced by
  `packages/devkit-spec/tests/integration/bundles/spec/test_bundle_budgets.py:17,39-41` (only 290 bytes of headroom),
  should wording stay within that 290-byte margin or tighten/extract existing prose so `RULE-skill-document-size`
  remains green?
- **Q3 (`planning.md` Rubric for `moonshot` & Tradeoff Escalation)**: What exact criteria replace the undefined
  *"genuinely better"* phrase in `planning.md:31-34` (and `CAP-DLV-proposal-planning#divergence-routing`), e.g.
  (a) structural coherence / retired complexity, (b) reversibility and lock-in cost, and (c) recurring maintenance or
  consumer leverage vs. immediate diff cost? Under what exact trigger must the planner escalate a short-term-effort
  vs. long-term-direction divergence as a Step 4 user question (`planning.md:41`) instead of silently picking the
  minimal diff — and can `planning.md` (currently 11,075 bytes, 1,213 bytes below the 12,288-byte budget) absorb the
  rubric cleanly?
- **Q4 (Calibrating Small vs. Strategic Proposals)**: How should `effort.md.jinja` (`lines 11-13,20`), `challenger.md`
  and `planning.md` keep small direction-open proposals (`classification.md:10`, `planning_effort: low` or localized
  `medium`) fast and free of over-engineering, while ensuring `medium`/`high` strategic proposals (those changing an
  accepted decision, contract, document kind or cross-package boundary, `effort.md.jinja:11-12`) weigh long-term
  trajectory and reversibility explicitly?
- **Q5 (`decision-writing.md` & `discovery/SKILL.md` / `idea-challenger.md` Symmetry)**: What minimal, non-redundant
  additions balance `decision-writing.md:32-36` (prompting trajectory, reversibility and ongoing maintenance drivers
  beside immediate effort and the status-quo option, while honoring `CAP-HARN-agent-guidance` §3's *One owner per
  writing rule* at `docs/capabilities/harness/CAP-HARN-agent-guidance.md:207-209`) and align
  `discovery/SKILL.md:30-36` + `idea-challenger.md:14-15` (contrasting a minimal-change premise against a
  target-architecture premise when direction is open, and treating existing ADRs or zero current local instances as
  *revision cost / premise* rather than automatic rejection)?
- **Q6 (Fallback When `moonshot` Is Unsupported on Host)**: On hosts where `moonshot.md` is `unsupported` (such as
  Antigravity, `moonshot.md:16-17`), `planning.md:29` and `ADR-brief-only-moonshot-subagent` forbid the main session
  from impersonating `moonshot` or fabricating brief-only designs. How should `planning.md` still protect against
  status-quo anchoring on such hosts (for example, relying on the overhauled bidirectional Challenger + requiring
  explicit option comparison of minimal-change vs. target-architecture in `proposal.md` at `medium`/`high` when
  `moonshot` is skipped) without violating `ADR-brief-only-moonshot-subagent`'s isolation contract?

## 3. Proposed Design & Impact

### 3.1 Challenger Overhaul (`challenger.md` & `review-loop.md`)

- **Role framing (`challenger.md:8`)**: Reframe Challenger from finding only *"what would make a proposal, spec or
  design fail or unnecessary"* to testing *both* unnecessary complexity *and* short-sighted design compromises that
  conflict with the proposal's drivers or create avoidable structural debt.
- **Bidirectional checklist (`challenger.md:14-19`)**:
  - **Item 1 (Proportionality & necessity)**: Replace the present-tense *"what breaks today without it"* test with a
    two-sided check: flag *unbacked complexity* (abstractions, layers or placeholders with no grounded requirement,
    recurring failure mode or stated driver), AND flag *under-scoped patches* when a narrow fix ignores a stated
    driver, duplicates truth or shifts recurring cost onto future work or consumer repositories.
  - **Item 2 (Alternative & reversibility)**: Keep checking for an existing capability, rule or simpler change with
    equivalent outcome, AND check whether a "smaller" change trades away reversibility, locks in a harder migration
    later, or preserves avoidable complexity that a cleaner design would retire.
  - **Item 4 (Contract conflicts & declared supersession)**: Keep checking MUST/MUST NOT rules, accepted ADRs,
    non-goals and repository boundaries (`challenger.md:17`), while distinguishing an *unacknowledged conflict* from an
    *explicitly declared supersession* (a PADR with `supersedes` or a `Replaces` rule draft in `target-docs.md`). For
    a declared supersession, attack its migration cost, affected references, clause completeness and whether the net
    simplification justifies revising the rule — rather than rejecting it merely because the old ADR exists.
  - **Items 3, 5, 6**: Retain Failure conditions, Unverifiable claims and Hidden decisions intact; explicitly include
    *silently trading away long-term trajectory for a smaller immediate diff* (or vice versa) as a Hidden decision
    requiring `Decision needed:`.
- **Recommendation rule (`challenger.md:23,29`)**: Replace *"Recommend the smallest change that meets the agreed
  acceptance criteria"* with *"Recommend the simplest change that satisfies both the agreed acceptance criteria and the
  proposal's stated decision drivers; when a smaller patch trades away reversibility, architectural coherence or
  recurring maintenance cost, name that tradeoff and mark an unsettled direction choice `Decision needed:`."*
- **Severity and lens alignment (`review-loop.md:62,100`)**:
  - Clarify Planning `P1` (`review-loop.md:62`): *"The design fails, or has an unacknowledged conflict with an accepted
    ADR or capability; a declared supersession (PADR `supersedes` or `Replaces` draft) is `P1` only when its migration
    or contract transition fails, otherwise `P2` for specification gaps or `Decision needed:` for human tradeoffs."*
  - Update the `challenger` `necessity` lens wording (`review-loop.md:100`) to reflect bidirectional proportionality
    and reversibility alongside simpler alternatives and hidden human choices, keeping item numbering aligned with
    `packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py:41` and staying within the
    12,288-byte `test_bundle_budgets.py` limit (`review-loop.md` has 290 bytes of headroom today).

### 3.2 Planning Tradeoff Rubric & Escalation (`planning.md` & `effort.md.jinja`)

- **Replace *"genuinely better"* with a 3-axis rubric (`planning.md:31-34`)**: Evaluate each `moonshot` divergence
  (and each compared option at `high`, `review-loop.md:87`, or when `moonshot` is skipped as `unsupported`) against
  three explicit axes:
  1. *Structural coherence & retired complexity* — does it unify ownership or retire recurring special cases?
  2. *Reversibility & lock-in cost* — how costly is changing course later (persisted formats, public CLI/document
     contracts, consumer repos) vs. paying the cost now?
  3. *Recurring maintenance leverage vs. immediate diff cost* — does one-time implementation effort remove repeated
     manual or agent-session friction?
- **Mandatory Step 4 tradeoff escalation (`planning.md:32-34,41`)**: When two viable options diverge along short-term
  diff cost vs. long-term structural health or reversibility — whether surfaced by `moonshot`, option comparison, or a
  Challenger `Decision needed:` finding — the Planning runner MUST present the tradeoff (cost now, cost later,
  reversibility, affected rules) in the Step 4 user question round rather than silently choosing the minimal patch or
  silently expanding scope.
- **Effort calibration (`effort.md.jinja:11-13,20`)**: Clarify that `low` Planning effort remains lean for small,
  localized direction-open proposals with no architectural lock-in, while `medium` and `high` apply the balanced
  Challenger and 3-axis rubric (and `high` explicitly compares a minimal-change option against a target-architecture
  option when structural trajectory is at stake).
- **`unsupported`-host fallback (`planning.md:29`)**: Preserve `ADR-brief-only-moonshot-subagent`'s rule against
  impersonating `moonshot` in the main session; when `moonshot` is skipped as `unsupported`, state clearly that
  Planning relies on explicit option contrast (minimal-change vs. target-architecture) plus the bidirectional
  Challenger rather than leaving status-quo bias unchecked.

### 3.3 Decision Writing & Pre-Proposal Discovery (`decision-writing.md`, `discovery/SKILL.md`, `idea-challenger.md`)

- **`decision-writing.md` (`lines 32-36`)**:
  - Under `Context & Problem Statement` (`line 32`), mention structural trajectory / recurring cost alongside current
    failure so an ADR is not forced to manufacture a "broken today" narrative.
  - Under `Decision Drivers` (`line 34`), prompt authors to state the relevant balance of immediate effort,
    reversibility/lock-in, structural coherence and ongoing maintenance cost (only the drivers that genuinely bear on
    the decision).
  - Under `Considered Options` (`lines 35-36`), keep *"Include keeping the current state when it was viable"*, and add
    that when a minimal tactical change and a deeper structural change are both viable, include both with their
    reversibility and recurring-cost trade-offs.
- **`discovery/SKILL.md` (`lines 30-36`) & `idea-challenger.md` (`lines 14-15`)**:
  - In `discovery/SKILL.md:30-35`, note that when exploring materially different premises for an existing codebase or
    workflow, contrasting a minimal-change premise against a target-architecture premise is useful where both are
    plausible, and that existing ADRs or zero current local instances represent *revision cost or an adoption premise*
    to examine rather than automatic rejection criteria.
  - In `idea-challenger.md:14-15`, symmetrically test both premature complexity and short-sighted patching that locks
    in avoidable constraints, while preserving its zero-findings and anti-bureaucracy discipline (`line 17`).

### 3.4 Explicit Non-Goals

- **No relaxation of implementation-stage scope discipline**: During Development (`sdd-spec`, `sdd-session`),
  agents MUST continue to *"Implement no Non-Goal and no unrequested feature, refactor or speculative scope"*
  (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja:39-40`) and MUST NOT add unused
  placeholder commands (`CAP-HARN-command-design` rule 6, `docs/capabilities/harness/CAP-HARN-command-design.md:33-34`).
  Direction debates belong in Discovery and Planning, not as unrequested scope creep during implementation.
- **No inflation of small proposals**: Small, localized proposals (`classification.md:10`, `planning_effort: low`) are
  not forced into architectural rewrites or multi-option matrices when no reversibility or cross-boundary tradeoff
  exists.
- **No weakening of `moonshot`'s isolation contract**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md`
  stays untouched; brief-only isolation, Claude Code `omitClaudeMd: true`, host status matrix and the ban on
  main-session `moonshot` impersonation (`ADR-brief-only-moonshot-subagent`, `ADR-moonshot-design-plus-ideas`) remain
  unchanged.
- **No Python CLI runtime rewrite**: Confirmed via `rg -n "challenger|moonshot" packages/devkit-spec/src/devkit_spec/features/`
  (zero matches) that no Python feature code parses Challenger checklist items or `planning.md` rubric text; no new
  CLI flags, envelope schema changes or mechanical rules are planned unless Planning identifies a concrete need.
- **No retroactive edits to historical ADRs**: Existing accepted ADRs under `docs/decisions/` are not rewritten; any
  new lasting policy decision produced by Planning is recorded as a PADR and promoted on handoff.

### 3.5 Bundle Authoring, Projection & Verification Impact

- **Authoring prerequisite**: Because this proposal modifies bundle skills, roles and instructions across three
  packages (`devkit-spec`, `devkit-docs`, `devkit-catalog`), Development MUST run `uv run devkit get-context authoring`
  and apply `agent-asset-writing` before editing bundle assets, keeping `review-loop.md` and `planning.md` under the
  12,288-byte `RULE-skill-document-size` / `test_bundle_budgets.py` limit.
- **Sync & projections**: After bundle edits, Development MUST run `uv run devkit sync` (updating `.devkit/managed/`
  and projected agent files under `.claude/`, `.codex/` and `.agents/`) and verify `uv run devkit sync --check` exits
  `0`.
- **Living Spec updates**: Development reconciles the affected capability rules and tables:
  - `CAP-DLV-proposal-planning` (`#divergence-routing`, `#moonshot-in-planning` fallback note if changed);
  - `CAP-DLV-delivery-roles` (Challenger role summary / `#spec-role-files` if touched);
  - `CAP-DLV-delivery-workflows` (`#activity-effort-sets-the-review-never-the-floor`,
    `#lens-fan-out-within-one-review-pass` if lens descriptions change);
  - `CAP-DLV-idea-discovery` (`#concrete-proposals`, `#critique-timing` if discovery premises/challenger rules shift);
  - `CAP-HARN-agent-guidance` (`decision-writing` table entry at line 197 if its documented scope expands).
- **Test impact**: Update and extend existing bundle guidance tests rather than inventing a parallel harness:
  - `packages/devkit-spec/tests/integration/bundles/spec/test_bundle_budgets.py` (byte limits for `planning.md` and
    `review-loop.md`), `test_review_fanout_guidance.py` (Challenger lens tokens at line 41),
    `test_effort_procedure.py`, `test_role_contracts.py` and `test_record_gaps_procedure.py`;
  - `packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py` and `test_decision_template.py`;
  - `packages/devkit-catalog/tests/integration/bundles/test_deep_research.py`.
- **Verification**: Run lint, type checks, `just test-affected`, `uv run devkit sync --check` and
  `uv run devkit rules check` before completion.

## 4. Lifecycle & Retirement Criteria

- **Preliminary decisions**: Record any lasting directional decision settled during Planning (for example, the
  Challenger bidirectional contract or the `P1` supersession calibration if it meets `decision-writing` admission
  criteria) with `uv run devkit spec proposal padr challenger-and-planning-direction-balance "<title>" --slug <slug> --summary "<Y-statement>"` in `decisions/`.
- **Research & evidence**: Store any option comparisons, before/after prompt exercises or `moonshot` returns in
  `materials/` (created with its first file).
- **On acceptance (`plan-accept`)**: Record `status: accepted` and `gate:plan-accept` via
  `uv run devkit spec proposal accept challenger-and-planning-direction-balance --by user`, merge `plan-challenger-and-planning-direction-balance`,
  and hand off to a spec bundle on `dev-challenger-and-planning-direction-balance`
  via `uv run devkit spec proposal handoff challenger-and-planning-direction-balance`; the proposal directory is deleted
  there and its PADRs are promoted to ADRs.
- **On rejection**: Run no worker and never write `status: rejected` on the base; one base commit deletes this proposal
  and preserves any lasting rejection ADR, useful research, open feedback and prerequisite dispositions with the user's
  decision and reason as a single decision sentence in the commit message, then
  `uv run devkit worktree finish plan-challenger-and-planning-direction-balance --discard` discards the Planning branch
  unmerged.
