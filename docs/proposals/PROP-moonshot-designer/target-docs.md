---
id: PROP-moonshot-designer-target
title: Living Spec targets for the moonshot subagent
proposal: PROP-moonshot-designer
status: draft
created_at: 2026-12-07
targets:
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
---

# Living Spec targets for `PROP-moonshot-designer`

The drafts apply the user's settled decisions in `proposal.md` §3 and the first Planning turn's resolutions of Q1-Q6
(`proposal.md` §2). Placement and isolation: `PADR-brief-only-moonshot-subagent`. Evidence:
`MAT-moonshot-isolation-evidence`, `MAT-moonshot-dogfood`. Drafts marked "pending" follow the recommended option of
an open user question in the `worker` envelope; the turn that folds the answer rewrites them.

## CAP-DIST-agent-projections

A new subsection "Moonshot Subagent" follows "Generic Development Subagents" in section 2. Its lead: the `docs`
bundle's `core` preset also ships `moonshot`, a subagent with a fixed stance outside the generic role-file set; its
body is its whole contract because a child without file reads cannot read a role file, and it declares
`x-git-actions: [read]` (`PADR-brief-only-moonshot-subagent`). Its host table:

| Subagent | Agent | Status | Native settings |
| --- | --- | --- | --- |
| `moonshot` | `claude-code` | `native` | `tools: [WebSearch, WebFetch]`, `omitClaudeMd: true`; Claude Code v2.1.271 or later |
| `moonshot` | `codex` | `emulated` | no tool allowlist and no per-child instruction switch: isolation rests on the brief |
| `moonshot` | `antigravity` | `unsupported` | no validated tool set without file reads |

The `claude-code` row is `native` only if Development's live check finds no repository-derived source in the
projected child's context: one run of the projected `moonshot` that reports which instruction, memory and git status
sources it received. If any remains (the user's auto memory, the git status snapshot), the row becomes `emulated`, or
the setting that removes it is added.

The entrypoints gain `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md`.

1. **Moonshot subagent**: [planned] WHEN a project syncs the `docs` bundle's `core` preset, devkit MUST project
   `moonshot` for each selected agent with the status and native settings of the moonshot host table, authoring no
   `level`, model or effort field.
   `packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py`.
2. **Moonshot brief**: [planned] The `moonshot` contract MUST direct the child to design only from the brief in its
   prompt and to read no repository file, document or command output even when its host allows it.
   `packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py`.
3. **Moonshot return**: [planned] The `moonshot` contract MUST direct the child to take an unreasonably ambitious
   stance and return one alternative design with the assumptions it relies on, as a reference input to the caller
   with no delivery authority: it modifies nothing and its return is never a deliverable.
   `packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py`.

## CAP-DOCS-document-model

Non-rule change in "Document asset distribution": the list of what `docs:core` owns gains "the `moonshot` subagent"
after the generic development subagents, citing `CAP-DIST-agent-projections`. No rule changes.

## CAP-DLV-delivery-roles

Non-rule change in section 4.1: the extension-key sentence adds that `moonshot` declares only `x-git-actions:
[read]`, and the model-level paragraph adds that `moonshot` omits level settings and inherits. No rule changes.

## CAP-DLV-proposal-planning

In-Scope gains "the moonshot consultation of Planning: its brief, classification and record". The question-round
procedure stays out of scope; these rules name only what the consultation adds to it. New rules after
`CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`. The Planning runner is the Host in `direct`
mode or the `planning-worker`, which nests the call (Host → worker → `moonshot`). All are Review only: by the user's
decision, no gate or rule check enforces the consultation.

1. **Moonshot in Planning**: [planned] WHEN a proposal's first Planning turn runs at `medium` or `high` effort, the
   Planning runner MUST spawn `moonshot` with the moonshot brief or record a one-line skip reason in that turn's
   `worker` summary. A `low` turn runs questions only
   (`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`) and names the effort as its skip
   reason. Review only.
2. **Moonshot brief contents**: [planned] The Planning runner MUST write the moonshot brief as the proposal's goal and
   success outcomes in its own words, citing no repository document, plus the hard invariants (secrets, destructive
   operations and published compatibility contracts) and the user's settled decisions and sizing as constraints
   without their rationale. Pending Q-brief; the declined alternative drops the settled decisions and sizing.
   Review only.
3. **No inline moonshot**: [planned] IF `moonshot` is unsupported on the host or not projected, THEN the Planning
   runner MUST record the skip reason instead of writing the alternative itself. Review only.
4. **Moonshot outside proposal Planning**: [planned] WHILE work runs at `spec` or `session` depth, the Host MUST NOT
   spawn `moonshot` unless the user requests it. Review only.
5. **Divergence classes**: [planned] WHEN `moonshot` returns, the Planning runner MUST classify each divergence between
   its design and the Planning design as rule-forced (an existing rule produced the difference), lacked context (the
   moonshot missed a fact), no better (the moonshot had the facts and no rule forced the choice, but its idea is not
   better) or genuinely better. Pending Q-divergence; the settled-as-is alternative drops "no better".
   Review only.
6. **Rule-forced divergences**: [planned] WHEN a divergence is rule-forced, or genuinely better and blocked by a rule,
   the Planning runner MUST put it in the user question round with three options: keep the rule, a one-off exception
   stated in the review or final report, or an ADR revision candidate, written as a PADR with `supersedes` in this
   proposal when the rule governs its design and otherwise as a follow-up draft proposal. Review only.
7. **Unblocked better divergences**: [planned] WHEN a divergence is genuinely better and no rule blocks it, the Planning
   runner MUST record it as a Planning decision in `proposal.md`, which the user sees at `plan-accept`. Pending
   Q-divergence; the settled-as-is alternative puts it in the question round with the three options of the
   **Rule-forced divergences** draft. Review only.
8. **Moonshot record**: [planned] WHEN a Planning turn runs `moonshot`, the Planning runner MUST save its return and
   the classification as the material `<YYYYMMDD>-<proposal-slug>-moonshot.md` (`id: MAT-<proposal-slug>-moonshot`,
   `-NN` for a repeated run) ending with the line `divergences <n>, raised <m>, adopted <k>`: `<m>` counts the
   divergences shown to the user, `<k>` reads `pending` until the answers fold and `0` when `<m>` is `0`, and
   `, isolation: brief only` follows when the host status is not `native`. Review only.
9. **Adoption count**: [planned] WHEN a Planning turn folds answers to raised divergences, or Planning ends by
   acceptance or a return for decomposition, the Planning runner MUST set `<k>` to the raised divergences whose idea or
   exception entered the proposal or produced a superseding PADR or follow-up draft proposal. Review only.
10. **Undocumented context**: [planned] WHEN a lacked-context divergence rests on a fact the Living Spec does not hold,
    the Planning runner SHOULD record it as feedback in that run's feedback sweep. Pending Q-undocumented-context;
    the declined alternative removes this draft. Review only.

## ARCH-04-1-ecosystem-boundaries

Non-rule change: the `devkit-docs` row of the responsibility table and the distribution-boundary rule text name the
`moonshot` subagent beside the generic development subagents. No constraint changes.

## Companion changes outside the Living Spec

Development keeps these in step with the drafts:

- the `spec` bundle's `planning` reference and `planning-worker` contract: the first-turn step that spawns
  `moonshot`, classifies and records, and finishes classification and any fold before that turn's `challenger` pass;
- the `spec-delegate` skill: `moonshot` is never substituted inline on an `unsupported` host;
- the devkit-docs package README list of what `docs:core` ships.

## Design, domain and operations impact

- **Design**: unaffected. `DESIGN-proposal-handoff` moves `materials/` unchanged and the moonshot material is an
  ordinary material; no design document describes subagent contents or Planning consultations.
- **Domain**: unaffected. `DOMAIN-delivery-relationships` gains no entity or relation: the run record is a line in a
  material, not a record kind.
- **Operations**: unaffected. `OPS-distribution-sync` already covers projecting a subagent and an `unsupported` host
  status; the moonshot adds no refusal path.
- **Architecture**: `ARCH-04-1-ecosystem-boundaries` names the subagent (above);
  `ARCH-05-4-distribution-components` names the `docs` bundle's subagents only as a class and is unaffected.
