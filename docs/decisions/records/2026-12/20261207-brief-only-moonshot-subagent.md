---
id: ADR-brief-only-moonshot-subagent
title: Brief-only moonshot subagent in the docs bundle
summary: For unanchored design alternatives in Planning, we ship a dedicated brief-only moonshot subagent in the docs bundle that proposal Planning runs by default, to keep repository rules out of its context by tool settings, accepting a fifth subagent file and instruction-only isolation on Codex.
proposal: SPEC-moonshot-designer
status: accepted
created_at: 2026-12-07
---

# [ADR-brief-only-moonshot-subagent] Brief-only moonshot subagent in the docs bundle

Superseded in part by `ADR-essential-delegation-package`: the placement of `moonshot` in the `docs` bundle; its isolation
and brief-only contract remain.

Superseded in part by `ADR-moonshot-by-judgment`: the default first-turn run at `medium` and
`high` effort and the counter line of the per-run material. The brief-only isolation, divergence routing, the rule
that a runner never writes `moonshot` designs itself and the per-run material stay.

Superseded in part by `ADR-bidirectional-planning-criticism`: the statements that only rule-forced and rule-blocked better divergences reach the user and that an unblocked better idea becomes a Planning decision.

Superseded in part by `ADR-moonshot-design-plus-ideas`: the statement that `moonshot` returns one alternative design and
its assumptions.

## 1. Context & Problem Statement

Proposal Planning compares options with `scout` and `challenger`, and both read the repository's rules; no role
designs from outside them, so a design shaped by rule inertia goes unchallenged. An agent that has read the rules stays
anchored by them even when allowed to break them, so the alternative must come from an agent that never received them.

Withholding by prompt does not hold: Claude Code loads `CLAUDE.md` and `AGENTS.md` into every custom and
`general-purpose` subagent, and every generic subagent of `ADR-generic-subagents-in-docs-bundle` can Read, Grep and
run Bash (`MAT-moonshot-isolation-evidence`). A child without file reads also cannot read a role file from disk.

## 2. Decision Drivers

- The alternative designer must not receive the repository's rules, conventions or decisions.
- Any workflow, not only spec Planning, can spawn it.
- Light: the owner expects an occasional idea, so no gate, dial or ledger.
- No gate, check or `required` policy is lowered, and no new exception mechanism is introduced.

## 3. Considered Options

- **A dedicated `moonshot` subagent in the `docs` bundle, isolated by host settings (selected)**: tool-enforced on
  Claude Code; costs a fifth subagent file whose body is its whole contract.
- **A `moonshot` role file on an existing generic subagent**: follows the role-file overlay form, but the child keeps
  Read, Bash and the injected `AGENTS.md`, so the rules stay in its context.
- **A brief plus read access to the code the change touches**: grounded, but code embodies the conventions the
  hypothesis withholds.
- **An external fresh process (`claude --bare`, `codex exec` outside the repository)**: strongest isolation, but a spawn
  outside the host's subagent tool is out of proportion to the expected benefit.
- **A compliance dial for the Planning thread**: rejected in `proposal.md` §1; exposure, not permission, causes the
  anchoring.

## 4. Decision Outcome

The choice is a dedicated brief-only `moonshot` subagent in the `docs` bundle, because the hypothesis holds that
exposure to the rules anchors a designer, host settings are the only cheap way to withhold them, and the `docs`
bundle is present in every development installation.

- The `docs` bundle's `core` preset ships `moonshot`, a subagent outside the generic role-file set whose body is its
  whole contract. → `CAP-DIST-agent-projections#moonshot-subagent` (MUST)
- On Claude Code it is projected with `omitClaudeMd: true` and a tool allowlist without file reads or shell; a host
  that cannot withhold repository context gets a status other than `native`. →
  `CAP-DIST-agent-projections#moonshot-subagent` (MUST)
- It designs from its brief alone (in spec Planning: the goal, the success outcomes, the hard invariants and the
  user's settled decisions and sizing), returns one alternative design and its assumptions, and has no delivery
  authority. → `CAP-DIST-agent-projections#moonshot-subagent` (MUST), `CAP-DLV-proposal-planning#moonshot-brief`
  (MUST)
- Proposal Planning runs it by default on its first turn at `medium` and `high` effort and records a one-line reason
  to skip it, never writing the alternative itself; `spec` and `session` depth work run it only on the user's
  request. No gate or rule check enforces either. → the former **Moonshot in Planning** rule of
  `CAP-DLV-proposal-planning`, `CAP-DLV-proposal-planning#moonshot-on-request` (MUST)
- The Planning runner routes each divergence by class (rule-forced, lacked context, no better, genuinely better):
  only rule-forced and rule-blocked better ones reach the user, with choices on existing paths (keep the rule, a
  one-off exception or an ADR revision candidate through supersession), and an unblocked better idea becomes a
  Planning decision. → `CAP-DLV-proposal-planning#divergence-routing` (MUST)
- Each run leaves one material in the proposal's `materials/` ending with `divergences <n>, raised <m>, adopted <k>`,
  which handoff preserves. → the former **Moonshot record** rule of `CAP-DLV-proposal-planning` (MUST)

## 5. Consequences

- The alternative arrives without the repository's conventions, so some divergences only show missing context; they
  are counted and cost a classification line each.
- On Codex and any host without a per-child instruction switch, isolation rests on the brief; the record says so.
- Managed-policy instructions still load under `omitClaudeMd` and the git status snapshot reaches the Claude Code
  subagent, while the user's auto memory never reaches a subagent that is not a fork
  (`MAT-moonshot-live-isolation-probe`); a Development live check decides whether that row stays `native`.
- The one dogfood run had `AGENTS.md` in context and still showed no repository-specific concept
  (`MAT-moonshot-dogfood`), which weakens the exposure hypothesis; the `isolation: brief only` tag keeps isolated and
  non-isolated runs separable in the records.
- Follow-up: if the records show no adopted divergence across many runs, the default can be narrowed to on-request by a
  later decision; nothing triggers that review automatically.

## 6. Confirmation

The projection test of `CAP-DIST-agent-projections#moonshot-subagent` checks the Claude Code settings and host
statuses, and one live run of the projected subagent on Claude Code reports which instruction, memory and git status
sources it received. The Planning default, classification and record are Review only: no mechanical check enforces
them, by decision.
