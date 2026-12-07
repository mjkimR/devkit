---
id: PROP-moonshot-designer-target
title: Living Spec targets for the moonshot subagent
proposal: SPEC-moonshot-designer
status: draft
created_at: 2026-12-07
targets:
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
---

# Living Spec targets for `SPEC-moonshot-designer`

The drafts apply the user's settled decisions and answers (`proposal.md` §2 and §3, historical Git `c91edc6ed86fb5a17c2e9b53e4a4826822261764:docs/proposals/PROP-moonshot-designer/envelopes/answer-01.yaml`) in
the slim form the user chose: four Planning rules and one projection rule. Placement and isolation:
`ADR-brief-only-moonshot-subagent`. Evidence: `MAT-moonshot-isolation-evidence`, `MAT-moonshot-dogfood`.

## CAP-DIST-agent-projections

A new subsection "Moonshot Subagent" follows "Generic Development Subagents" in section 2: the `docs` bundle's `core`
preset also ships `moonshot`, a subagent with a fixed stance outside the generic role-file set, whose body is its
whole contract because a child without file reads cannot read a role file (`ADR-brief-only-moonshot-subagent`). Its
host table:

| Subagent | Agent | Status | Native settings |
| --- | --- | --- | --- |
| `moonshot` | `claude-code` | `native` | `tools: [WebSearch, WebFetch]`, `omitClaudeMd: true`; Claude Code v2.1.271 or later |
| `moonshot` | `codex` | `emulated` | no tool allowlist and no per-child instruction switch: isolation rests on the brief |
| `moonshot` | `antigravity` | `unsupported` | no validated tool set without file reads |

The `claude-code` row stays `native` only if Development's live run of the projected child finds no
repository-derived instruction, memory or git status source in its context; otherwise it becomes `emulated`. The
entrypoints gain `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md`.

1. **Moonshot subagent**: [planned] WHEN a project syncs the `docs` bundle's `core` preset, devkit MUST project
   `moonshot` for each selected agent with the status and native settings of the moonshot host table and
   `x-git-actions: [read]`, its contract directing the child to design only from the brief in its prompt, read no
   repository content, and return one ambitious alternative design with its assumptions while modifying nothing.
   `packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py`.

## CAP-DOCS-document-model

Non-rule change in "Document asset distribution": the inventory of what `docs:core` owns gains "the `moonshot`
subagent" after the generic development subagents, citing `CAP-DIST-agent-projections`.

## CAP-DLV-proposal-planning

New rules after `CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`. The Planning runner is the
Host in `direct` mode or the `planning-worker`. By the user's decision no gate or rule check enforces them.

1. **Moonshot in Planning**: [planned] WHEN a proposal's first Planning turn runs at `medium` or `high` effort, the
   Planning runner MUST spawn `moonshot` or record a one-line skip reason in that turn's `worker` summary; a missing
   or `unsupported` moonshot is a skip, never an alternative the runner writes itself. A `low` turn runs questions
   only (`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`) and names the effort as its
   reason. Review only.
2. **Moonshot on request**: [planned] WHILE work runs at `spec` or `session` depth, the Host MUST NOT spawn
   `moonshot` unless the user requests it. Review only.
3. **Moonshot brief**: [planned] The Planning runner MUST give `moonshot` only the proposal's goal and success
   outcomes in its own words, the hard invariants (secrets, destructive operations and published compatibility
   contracts) and the user's settled decisions and sizing as constraints without their rationale, withholding
   steering, decisions, capabilities, architecture, conventions and source code. Review only.
4. **Divergence routing**: [planned] WHEN `moonshot` returns, the Planning runner MUST route each divergence from the
   Planning design by its class: a rule-forced one, or a genuinely better one a rule blocks, to the user question round
   with the choices keep the rule, a one-off exception or an ADR revision candidate; a genuinely better one no rule
   blocks to a Planning decision in `proposal.md`; a lacked-context or no-better one to the count only. A lacked-context
   divergence resting on a fact the Living Spec does not hold SHOULD also become feedback in the run's feedback sweep.
   Review only.
5. **Moonshot record**: [planned] WHEN a Planning turn runs `moonshot`, the Planning runner MUST save its return and
   the classification as one material in the proposal's `materials/` ending with the line
   `divergences <n>, raised <m>, adopted <k>`, followed by `, isolation: brief only` when the host status is not
   `native`. Review only.

## Companion changes outside the Living Spec

Each is kept because the drafts break without it:

- the `spec` bundle's `planning` reference: the first-turn step that spawns `moonshot`, classifies and records, with
  the operational detail moved out of the rules (the material name `<YYYYMMDD>-<proposal-slug>-moonshot.md`, `-NN`
  for a repeat; `<m>` counts divergences shown to the user; `<k>` reads `pending` until the answers fold, `0` when
  `<m>` is `0`, and is set at the fold, acceptance or decomposition return; the ADR revision candidate is a PADR with
  `supersedes` in this proposal or a follow-up draft; classification finishes before that turn's `challenger` pass);
- the `planning-worker` contract: the instruction to spawn `moonshot` as a nested role;
- the `spec-delegate` skill: `moonshot` is never substituted inline on an `unsupported` host.

## Design, domain and operations impact

- **Design**: unaffected. `DESIGN-proposal-handoff` moves `materials/` unchanged and the moonshot material is an
  ordinary material; no design document describes subagent contents or Planning consultations.
- **Domain**: unaffected. `DOMAIN-delivery-relationships` gains no entity or relation: the run record is a line in a
  material, not a record kind.
- **Operations**: unaffected. `OPS-distribution-sync` already covers projecting a subagent and an `unsupported` host
  status; the moonshot adds no refusal path.
- **Architecture**: unaffected. `ARCH-04-1-ecosystem-boundaries` and `ARCH-05-4-distribution-components` name the
  `docs` bundle's subagents as a class; the moonshot adds no package boundary.
