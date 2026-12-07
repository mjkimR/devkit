---
id: SPEC-moonshot-designer
title: Moonshot designer subagent for unanchored alternatives
summary: Add a brief-only moonshot subagent to the docs bundle that designs one alternative from the intent, success outcomes and hard invariants alone, so proposal Planning sees perspectives that existing rules would otherwise anchor away.
status: planned
created: 2026-12-07
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-moonshot-designer] Moonshot designer subagent for unanchored alternatives

## 1. Problem Statement & Motivation

Handed off from proposal PROP-moonshot-designer on 2026-12-07.
- **Preserved Materials**: `docs/materials/2026-12/20261207-moonshot-designer`
- Target Docs Blueprint: `PROP-moonshot-designer-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

During proposal Planning, agents sometimes shape a design around existing rules out of inertia: "the rules say so, so
the structure is X". They rarely ask whether a rule is essentially needed for this work, and they rarely produce a
genuinely new perspective.

Effort-driven Planning already compares options with `scout` and `challenger`
(`.devkit/managed/spec/skills/spec/references/effort.md:20`). No role generates options outside current constraints:

- `challenger` attacks a proposal; it finds "what would make a proposal, spec or design fail or unnecessary"
  (`.devkit/managed/spec/roles/challenger.md:8`) and proposes no alternative design.
- The proposal template has no alternatives section (`.devkit/managed/spec/templates/proposal.md`, sections 1 to 4).

`CAP-DLV-idea-discovery` already allows "bounded independent exploration … without delivery authority". This draft
applies the same stance to Planning.

**Hypothesis.** An agent that never reads the repository's rules, given only the goal, the success outcomes and the
hard invariants, produces designs the rule-reading Planning thread misses. Comparing the two designs shows which rules
shaped the main design and which of those were inertia.

Evidence so far is weak but real: during the brainstorm that produced this draft, a short moonshot trial (an agent
given no repository rules) produced the reframing below, which the rule-reading thread had not reached.

#### Rejected alternative: a compliance dial

A "compliance level" dial was considered: default (follow everything), level 1 (question rules held by inertia),
level 2 (actively consider overturning ADRs) and level 3 (ignore every rule including steering, reconcile later). It
is rejected for these reasons:

- Inertia comes from exposure, not permission. An agent that has read the rules stays anchored by them even when it
  is allowed to break them.
- One scalar cannot express "invariants hard, conventions off" at the same time.
- It conflicts with the spec constitution: a mandatory check beats an instruction and relevant instructions are read
  before acting (`.devkit/managed/spec/AGENTS.md:15`), and effort never lowers gates, exit checks or `required`
  policies (`.devkit/managed/spec/skills/spec/references/effort.md:27`).
- "Reconcile afterwards" collides with "never rewrite documentation to endorse" defects
  (`.devkit/managed/spec/AGENTS.md:72`).
- It has no learning loop that records which rules turned out to be inertia.

The approach below withholds rules from one isolated agent instead of loosening them for the Planning thread.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Moonshot designer subagent for unanchored alternatives so that system capabilities are extended.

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

The first Planning turn settled these from evidence and the user's settled decisions; reasons are in the Planning
decisions below.

- **Q1** (settled): the role name is `moonshot`.
- **Q2** (settled): brief only, enforced by host settings where the host allows it; no source code access.
- **Q3** (settled): no prompt variants; a caller may phrase its brief as it likes.
- **Q4** (settled): one material in the proposal's `materials/`, which handoff preserves.
- **Q5** (settled): no scheduled review; the records stay searchable for whenever the owner wants to revisit the
  default.
- **Q6** (settled): any workflow spawns `moonshot` by name with its own brief; no consumer contract beyond spec
  Planning is added.

The user's answers to the first round (historical Git `c91edc6ed86fb5a17c2e9b53e4a4826822261764:docs/proposals/PROP-moonshot-designer/envelopes/answer-01.yaml`) add a "no better" class, route an unblocked
genuinely better idea to a Planning decision, turn undocumented context into feedback and put the settled decisions
and sizing in the brief. No question remains.

### 3. Proposed Design & Impact

Living Spec changes and rule drafts: `PROP-moonshot-designer-target`. Placement and isolation:
`ADR-brief-only-moonshot-subagent`.

#### Placement

- A dedicated `moonshot` subagent owned by the `docs` bundle in devkit-docs, not by devkit-spec. Other workflows can
  then use it as well as spec Planning: adaptive-dev, docs work and any work that wants an unanchored alternative.
- `SPEC-generic-subagents` has landed: the `docs` bundle ships `role-worker`, `scout`, `reviewer` and `implementer`,
  specialized by role files (`ADR-generic-subagents-in-docs-bundle`). The moonshot does not take that overlay form:
  every generic subagent can read files and receives the injected `AGENTS.md`, and a child without file reads cannot
  read a role file. It is a fifth subagent with its own host permission set and a body that is its whole contract.

#### Role contract

- **Input**, and nothing else:
  - the intent or goal;
  - the acceptance criteria or success outcomes;
  - the hard invariants: secrets, destructive operations and published compatibility contracts (the Guardrails in
    the repository's `AGENTS.md`);
  - in spec Planning, the user's settled decisions and sizing, as constraints without their rationale.
- **Withheld on purpose**: steering documents, ADRs and PADRs, capabilities, architecture documents, conventions and
  source code.
- **Isolation**: on Claude Code (v2.1.271 or later), `omitClaudeMd: true` and `tools: [WebSearch, WebFetch]` keep
  `CLAUDE.md`, `AGENTS.md` and file reads out of its context; a Development live check confirms what the projected
  child still receives, and the row becomes `emulated` if a repository-derived source remains. Codex has no per-child
  switch, so it is `emulated` and isolation rests on the brief; Antigravity is `unsupported`
  (`MAT-moonshot-isolation-evidence`).
- **Stance**: be unreasonably ambitious and try unorthodox hypotheses.
- **Output**: one alternative design and the assumptions it relied on.
- **Authority**: no delivery authority; it modifies nothing. Its output is a reference input to the caller, never a
  deliverable.

#### Spec consumer: Planning

- Proposal-depth Planning runs the moonshot by default on its first turn at `medium` and `high` effort, in parallel
  with the main Planning. Skipping it takes a one-line reason in that turn's `worker` summary; a `low` turn runs
  questions only and names the effort as its reason. A missing or `unsupported` moonshot is a skip, never an
  alternative the runner writes itself.
- `spec` and `session` depths run it only on the user's request, because work that goes straight to a spec already
  has a clear direction.
- It is a default step, not a gate: no mechanical gate or rule check enforces it.
- The Planning runner (the Host in `direct` mode or the `planning-worker`) compares the two designs and routes each
  divergence by its class:
  - rule-forced (an existing rule produced the difference), or genuinely better but blocked by a rule: the user
    question round, with three choices on existing paths: keep the rule, a one-off exception stated in the review or
    final report (`.devkit/managed/spec/AGENTS.md:40`), or an ADR revision candidate through supersession;
  - genuinely better and blocked by no rule: a Planning decision in `proposal.md`, shown at `plan-accept`;
  - lacked context: counted; when the missing fact is one the Living Spec does not hold, it SHOULD become feedback in
    the run's Planning feedback sweep;
  - no better (the moonshot had the facts and no rule forced the choice, but its idea is not better): counted.
- Each run saves the moonshot return and the classification as one material in `materials/`, ending with the line
  `divergences n, raised m, adopted k` (plus `isolation: brief only` on a non-`native` host). These counts are the
  data for later widening or narrowing the default. The counting details live in the `planning` reference.

#### Planning decisions

- **Name** (Q1): `moonshot`. It is the working name, names the stance and collides with no glossary term.
- **Brief only** (Q2): the hypothesis is that exposure anchors; code embodies the conventions it withholds, and the
  dogfood moonshot itself called "code embeds fewer rules" only partly true (`MAT-moonshot-dogfood` D1). Missing
  grounding shows up as lacked-context divergences, which cost one classification line.
- **Dedicated subagent** (placement): a role file on an existing generic subagent keeps the rules in context; see
  `ADR-brief-only-moonshot-subagent`.
- **No variants** (Q3): the owner expects an occasional idea; variants add contract surface no run has needed.
- **Record in `materials/`** (Q4): envelopes are dropped at handoff
  (`CAP-DLV-proposal-planning#workflow-records-stay-behind-acceptance-carries-by-name`) while `materials/` is
  preserved, and the moonshot return needs a home for the user to read anyway. No new envelope kind or field.
- **No review schedule** (Q5): a scheduled review would be a new procedure for a modest expectation; the
  `ADR-brief-only-moonshot-subagent` follow-up names the narrowing path.
- **Other consumers** (Q6): spawning by subagent name already works for any workflow
  (`CAP-DLV-delivery-roles#spawn-by-role-file`, `CAP-DLV-idea-discovery#local-delegation`); adaptive-dev stays out of
  scope (`boundaries.excludes`).
- **Divergence routing** (user, q1 and q2): four classes; only rule-forced and rule-blocked better divergences reach
  the question round, an unblocked better idea becomes a Planning decision, and undocumented context becomes
  feedback (SHOULD).
- **Brief carries settled decisions** (user, q3): the user's direction is not a repository rule, and omitting it
  produced a predictable lacked-context divergence in the dogfood run (D2).
- **Slim contract** (user): capability rules state only when the moonshot runs, its brief, divergence routing and the
  record; the subagent is one projection rule plus its host table. Operational detail moves to the `planning`
  reference or is dropped:
  - the adoption count semantics (`pending`, `0` when nothing is raised, set at fold, acceptance or decomposition
    return): moved to the `planning` reference;
  - classification before that turn's `challenger` pass: moved to the `planning` reference;
  - the material name `<YYYYMMDD>-<proposal-slug>-moonshot.md` with `-NN` for a repeat: moved to the `planning`
    reference;
  - the ADR revision path (a PADR with `supersedes` in this proposal, or a follow-up draft): moved to the `planning`
    reference;
  - separate **Moonshot brief** and **Moonshot return** rules in `CAP-DIST-agent-projections`: folded into the single
    projection rule and the subagent body;
  - the **No inline moonshot** rule: folded into the run rule as its skip clause;
  - the `CAP-DLV-proposal-planning` In-Scope addition: dropped, the rules' presence states the scope;
  - the `CAP-DLV-delivery-roles` §4.1 note: dropped, its sentence covers the generic subagents only and stays true;
  - the `ARCH-04-1-ecosystem-boundaries` row: dropped, it names the docs bundle's subagent class and the moonshot adds
    no package boundary;
  - the devkit-docs README list: dropped, an omitted line in a summary list breaks nothing.
- **Effort**: `dev_effort` stays `medium`: the change spans two packages (a new subagent with a projection test and a
  live isolation check, and spec Planning guidance), and the live check can change a host status; `low` is for
  direction with nothing left to criticize.

#### Non-goals

- No compliance dial.
- No lowering of any gate, check or `required` policy.
- No new exception mechanism.
- Moonshot output never lands as a deliverable.
- The moonshot does not replace `challenger`.

### 4. Lifecycle & Retirement Criteria

<!--
- Preliminary decisions: devkit spec proposal padr moonshot-designer "<title>" --summary "<Y-statement: For <context>, we <decision>, to <quality>, accepting <downside>.>" records a PADR in decisions/.
- Research: collect benchmarks and references in materials/ (created with its first file).
- On acceptance (plan-accept): devkit spec proposal accept moonshot-designer --by user records gate:plan-accept and status:
  accepted, then the Planning branch is merged; an eligible draft may instead be accepted with --direct on the base,
  without Planning. Development starts with devkit spec proposal handoff moonshot-designer.
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-moonshot-designer --discard deletes the Planning branch unmerged.
-->

