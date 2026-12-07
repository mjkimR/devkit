---
id: SPEC-moonshot-designer
title: Moonshot designer subagent for unanchored alternatives
summary: Add a brief-only moonshot subagent to the docs bundle that designs one alternative from the intent, success outcomes and hard invariants alone, so proposal Planning sees perspectives that existing rules would otherwise anchor away.
status: in-progress
created: 2026-12-07
related_capabilities:
  - CAP-DIST-agent-projections
  - CAP-DOCS-document-model
  - CAP-DLV-proposal-planning
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-moonshot-designer] Moonshot designer subagent for unanchored alternatives

## 1. Problem Statement & Motivation

Handed off from proposal PROP-moonshot-designer on 2026-12-07.
- **Preserved Materials**: `docs/materials/2026-12/20261207-moonshot-designer`
- Target Docs Blueprint: `PROP-moonshot-designer-target` (Living Spec targets for this plan and reconcile.md)
- Placement and isolation decision: `ADR-brief-only-moonshot-subagent`. Evidence: `MAT-moonshot-isolation-evidence`,
  `MAT-moonshot-dogfood`.

During proposal Planning, agents sometimes shape a design around existing rules out of inertia: "the rules say so, so
the structure is X". They rarely ask whether a rule is essentially needed for this work, and they rarely produce a
genuinely new perspective. Effort-driven Planning compares options with `scout` and `challenger`, and both read the
repository's rules; `challenger` attacks a proposal and proposes no alternative design. No role designs from outside
the current constraints.

**Hypothesis.** An agent that never reads the repository's rules, given only the goal, the success outcomes and the
hard invariants, produces designs the rule-reading Planning thread misses. Comparing the two designs shows which rules
shaped the main design and which of those were inertia. Inertia comes from exposure, not permission, so the
alternative must come from an agent that never received the rules; a "compliance dial" that loosens rules for the
Planning thread was rejected in Planning for that reason and because it would lower gates.

This spec delivers the accepted direction: a dedicated brief-only `moonshot` subagent in the `docs` bundle, run by
default on a proposal's first Planning turn at `medium` and `high` effort, with its divergences routed by class and
recorded as one material per run.

## 2. User Stories

- **US-1**: As a Planning runner (the Host in `direct` mode or the `planning-worker`), I want to spawn a `moonshot`
  subagent that receives only a brief, so that I see one alternative design that the repository's rules did not
  anchor.
- **US-2**: As the project owner, I want each moonshot run's divergences classified, the rule-related ones put to me
  and the run counted in a material, so that I can decide which rules were inertia and later widen or narrow the
  default from the records.
- **US-3**: As any workflow's agent (adaptive-dev, docs work), I want to spawn `moonshot` by name with my own brief,
  so that an unanchored alternative is available outside spec Planning too.

## 3. Non-Goals

1. **Scope Excluded**: No compliance dial and no lowering of any gate, check or `required` policy.
2. **Scope Excluded**: No new exception mechanism; divergence choices use existing paths (keep the rule, a one-off
   exception stated in the review or final report, an ADR revision through supersession).
3. **Scope Excluded**: Moonshot output never lands as a deliverable, and the moonshot does not replace `challenger`.
4. **Scope Excluded**: No mechanical gate or rule check enforces the Planning default, the classification or the
   record: they are Review only by the user's decision.
5. **Scope Excluded**: No prompt variants, no scheduled review of the default, no new envelope kind or field.
6. **Scope Excluded**: No adaptive-dev guidance change (`packages/devkit-adaptive/` is excluded); other workflows
   spawn `moonshot` by name without a consumer contract of their own.
7. **Scope Excluded**: No external fresh-process isolation (`claude --bare`, `codex exec` outside the repository).

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The core preset projects the moonshot subagent per host

- **Given** a project selecting the `docs` bundle's `core` preset for `claude-code`, `codex` and `antigravity`
- **When** the project syncs
- **Then** `.claude/agents/moonshot.md` has exactly the keys `name`, `description`, `tools: [WebSearch, WebFetch]` and
  `omitClaudeMd: true` and its prompt states `Host projection: native.`; `.codex/agents/moonshot.toml` has exactly
  `name`, `description` and `developer_instructions` and states `Host projection: emulated.`; no
  `.agents/agents/moonshot.md` exists; and the receipt records `moonshot` among the `docs` subagent assets.

### [AC-02] The moonshot contract is brief-only and self-contained

- **Given** the source contract `subagents/moonshot.md` of the `docs` bundle
- **When** it is read with the subagent contract reader
- **Then** its extensions are exactly `x-git-actions: [read]`, it sets no `level`, `skill`, model or effort, and its
  body directs the child to design only from the brief in its prompt, to read no repository content, to return one
  ambitious alternative design with its assumptions and to modify nothing; the body cites no repository document ID,
  names no role file and runs no `get-context`.

### [AC-03] The Living Spec states the moonshot projection and Planning rules as current

- **Given** the drafts of `PROP-moonshot-designer-target`
- **When** Development writes them into their owner documents
- **Then** `CAP-DIST-agent-projections` has a "Moonshot Subagent" subsection with the host table and the current rule
  `#moonshot-subagent` naming its test, with the contract among its entrypoints;
  `CAP-DOCS-document-model` lists the `moonshot` subagent in the `docs:core` inventory; `CAP-DLV-proposal-planning`
  has the current rules `#moonshot-in-planning`, `#moonshot-on-request`, `#moonshot-brief`, `#divergence-routing` and
  `#moonshot-record`, each ending "Review only."; and `uv run devkit rules check` on the three files and this unit
  reports 0 errors.

### [AC-04] Spec Planning guidance runs, routes and records the moonshot

- **Given** the `spec` bundle's `planning` reference, `planning-worker` contract and `spec-delegate` skill
- **When** a Planning runner reads them on a proposal's first turn
- **Then** the `planning` reference names the first-turn spawn at `medium` and `high` effort with its skip reasons,
  the brief and its withheld sources, the four divergence classes with their routes, classification before that
  turn's `challenger` pass, the material name `<YYYYMMDD>-<proposal-slug>-moonshot.md` with `-NN` for a repeat, the
  final line `divergences <n>, raised <m>, adopted <k>` with its `isolation: brief only` suffix, the meaning of `<m>`
  and `<k>` (`pending`, `0`, set at the fold, acceptance or decomposition return) and the ADR revision candidate path;
  the `planning-worker` contract directs it to spawn `moonshot` as a nested role; and `spec-delegate` states that
  `moonshot` is never substituted in the main session and runs outside proposal Planning only on the user's request.

### [AC-05] Sync outputs are committed and the workspace matches

- **Given** the changed `docs` and `spec` bundle sources
- **When** `uv run devkit sync` runs and its tracked outputs are committed
- **Then** `uv run devkit sync --check` exits `0` with `[OK: the workspace matches the selection]`, and this
  repository's `.claude/agents/moonshot.md` and `.codex/agents/moonshot.toml` exist with no
  `.agents/agents/moonshot.md`.

### [AC-06] The live isolation check is reported, never assumed

- **Given** the projected Claude Code `moonshot`
- **When** Development attempts one live spawn of it in its environment
- **Then** `reconcile.md` and the `worker` envelope record either the sources of repository-derived instruction,
  memory and git status the child reported, or that the check did not run and why; a check that did not run leaves
  the `claude-code` row `native` as the accepted table states and is reported as open, never as passed.

## 5. Assumptions

1. The new `CAP-DLV-proposal-planning` rules take the next free numbers (23 to 27) after rule 22 instead of numbers
   right after rule 17: accepted ADRs and `CAP-DLV-spec-bundles` cite rules 18 to 22 by number, and
   `docs/decisions/` is outside this spec's write scope. Rule IDs are slug-based, so placement changes no citation.
2. The drafts are delivered whole, so each is written as a current rule without the `[planned]` marker
   (`CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`).
3. The Codex block carries no `sandbox_mode`, exactly as the accepted host table states; the child inherits the
   parent's sandbox and its "modify nothing" limit rests on the contract text.
4. The contract authors no `level`: the child inherits the caller's model by `CAP-DIST-agent-projections` §3 default
   inheritance, which the accepted contract does not restrict.
5. The `docs` bundle version is not bumped: bundle versions change only at release.
6. The `spec` bundle companion changes are agent guidance with Review only rules; their verification is the review and
   the existing `spec` bundle guidance tests, which stay green. `packages/devkit-spec/tests/` is outside the accepted
   boundaries, so no new test is added there.

## 6. Settled Planning Decisions

Carried from the accepted proposal; reasons are in its history and `ADR-brief-only-moonshot-subagent`.

- Name `moonshot`; brief only, enforced by host settings where the host allows it, with no source code access.
- A dedicated fifth subagent in the `docs` bundle, not a role file on a generic subagent: a child without file reads
  cannot read a role file, and every generic subagent receives the injected `AGENTS.md`.
- Isolation: Claude Code (v2.1.271 or later) `omitClaudeMd: true` and `tools: [WebSearch, WebFetch]`, `native`
  pending a live check; Codex `emulated` (isolation rests on the brief); Antigravity `unsupported`.
- The brief carries the goal, success outcomes, hard invariants and, in spec Planning, the user's settled decisions
  and sizing as constraints without their rationale.
- Four divergence classes: rule-forced and rule-blocked better reach the question round; an unblocked better idea
  becomes a Planning decision; lacked-context and no-better are counted, and undocumented context SHOULD become
  feedback.
- One material per run in the proposal's `materials/`, which handoff preserves; no scheduled review.
- Slim contract: capability rules state only when the moonshot runs, its brief, the routing and the record;
  operational detail lives in the `planning` reference.
- `dev_effort` `medium`.
