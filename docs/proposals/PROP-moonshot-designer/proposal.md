---
id: PROP-moonshot-designer
title: Moonshot designer subagent for unanchored alternatives
summary: "Add a generic read-only moonshot subagent to the docs bundle that designs one alternative from the intent, success outcomes and hard invariants alone, so proposal Planning sees perspectives that existing rules would otherwise anchor away."
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-07
target_area: delivery/
priority: medium                      # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (bundles and dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - delivery/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/
  excludes:
    - docs/decisions/
    - packages/devkit-adaptive/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-moonshot-designer] Moonshot designer subagent for unanchored alternatives

## 1. Background & Hypothesis

During proposal Planning, agents sometimes shape a design around existing rules out of inertia: "the rules say so, so
the structure is X". They rarely ask whether a rule is essentially needed for this work, and they rarely produce a
genuinely new perspective.

Effort-driven Planning already compares options with `scout` and `challenger`
(`.devkit/managed/spec/skills/spec/references/effort.md:20`). No role generates options outside current constraints:

- `challenger` attacks a proposal; it finds "what would make a proposal, spec or design fail or unnecessary"
  (`.devkit/managed/spec/subagents/challenger.md:26`) and proposes no alternative design.
- The proposal template has no alternatives section (`.devkit/managed/spec/templates/proposal.md`, sections 1 to 4).

`CAP-DLV-idea-discovery` already allows "bounded independent exploration … without delivery authority". This draft
applies the same stance to Planning.

**Hypothesis.** An agent that never reads the repository's rules, given only the goal, the success outcomes and the
hard invariants, produces designs the rule-reading Planning thread misses. Comparing the two designs shows which rules
shaped the main design and which of those were inertia.

Evidence so far is weak but real: during the brainstorm that produced this draft, a short moonshot trial (an agent
given no repository rules) produced the reframing below, which the rule-reading thread had not reached.

### Rejected alternative: a compliance dial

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

## 2. Technical Spike Questions

- **Q1**: Final role name. `moonshot` is the working name.
- **Q2**: May the moonshot read source code, or only the brief? Brief-only is more radical; code access is more
  grounded but exposes it to the conventions the code embodies.
- **Q3**: Should the role offer optional prompt variants, such as "frame transplant" (redesign as if the system were
  X)?
- **Q4**: Where does the one-line record per run live: the proposal's Planning decisions, the `worker` envelope
  summary, or a field of its own?
- **Q5**: When is the record reviewed to decide whether to widen or narrow the default, for example after N proposal
  Plannings?
- **Q6**: How do other bundles (adaptive-dev, docs work) invoke it, and what contract does each add?

## 3. Proposed Design & Impact

### Placement

- A generic `moonshot` subagent owned by the `docs` bundle in devkit-docs, not by devkit-spec. Other workflows can
  then use it as well as spec Planning: adaptive-dev, docs work and any work that wants an unanchored alternative.
- `SPEC-generic-subagents` is a sibling with the same placement direction: a generic body in the `docs` bundle, and
  each consumer adds its contract at spawn time. This draft stays independent of it and is not blocked by it; if that
  proposal lands first, the moonshot follows its overlay form.

### Role contract

- **Input**, and nothing else:
  - the intent or goal;
  - the acceptance criteria or success outcomes;
  - the hard invariants: secrets, destructive operations and published compatibility contracts (the Guardrails in
    the repository's `AGENTS.md`).
- **Withheld on purpose**: steering documents, ADRs and PADRs, capabilities, architecture documents and conventions.
- **Stance**: be unreasonably ambitious and try unorthodox hypotheses.
- **Output**: one alternative design and the assumptions it relied on.
- **Authority**: read-only, with no delivery authority. Its output is a reference input to the caller, never a
  deliverable.

### Spec consumer: Planning

- Proposal-depth Planning runs the moonshot by default, in parallel with the main Planning. Skipping it takes a
  one-line reason.
- `spec` and `session` depths run it only on the user's request, because work that goes straight to a spec already
  has a clear direction.
- It is a default step, not a gate: no mechanical gate or rule check enforces it.
- The Host compares the two designs and classifies each divergence:
  - (a) rule-forced: an existing rule produced the difference;
  - (b) the moonshot lacked context;
  - (c) the moonshot design is genuinely better.
- Only (a) and (c) go to the user, each with three choices, all on existing paths:
  - keep the rule;
  - a one-off exception, stated in the review or final report (`.devkit/managed/spec/AGENTS.md:40`);
  - an ADR revision candidate, through supersession: a new ADR with `supersedes`.
- Each run records one line in the Planning result: divergences n, raised m, adopted k. These counts are the data for
  later widening or narrowing the default.

### Non-goals

- No compliance dial.
- No lowering of any gate, check or `required` policy.
- No new exception mechanism.
- Moonshot output never lands as a deliverable.
- The moonshot does not replace `challenger`.

## 4. Lifecycle & Retirement Criteria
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
