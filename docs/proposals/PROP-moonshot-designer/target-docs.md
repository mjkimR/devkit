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
---

# Living Spec targets for `PROP-moonshot-designer`

The drafts apply the user's settled decisions in `proposal.md` §3 and the first Planning turn's resolutions of Q1-Q6
(`proposal.md` §2). Placement and isolation: `PADR-brief-only-moonshot-subagent`. Evidence:
`MAT-moonshot-isolation-evidence`, `MAT-moonshot-dogfood`. Drafts marked "pending" follow the recommended option of
an open user question in the `worker` envelope; the turn that folds the answer rewrites them.

## CAP-DIST-agent-projections

A new subsection "Moonshot Subagent" follows "Generic Development Subagents" in section 2. Its lead: the `docs`
bundle's `core` preset also ships `moonshot`, a subagent with a fixed stance outside the generic role-file set; its
body is its whole contract because a child without file reads cannot read a role file
(`PADR-brief-only-moonshot-subagent`). Its host table:

| Subagent | Agent | Status | Native settings |
| --- | --- | --- | --- |
| `moonshot` | `claude-code` | `native` | `tools: [WebSearch, WebFetch]`, `omitClaudeMd: true` |
| `moonshot` | `codex` | `emulated` | no tool allowlist and no per-child instruction switch: isolation rests on the brief |
| `moonshot` | `antigravity` | `unsupported` | no validated tool set without file reads |

The entrypoints gain `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/moonshot.md`.

1. **Moonshot subagent**: [planned] WHEN a project syncs the `docs` bundle's `core` preset, devkit MUST project
   `moonshot` for each selected agent with the status and native settings of the moonshot host table, authoring no
   `level`, model or effort field.
   `packages/devkit-docs/tests/integration/bundles/docs/`.
2. **Moonshot brief**: [planned] The `moonshot` contract MUST direct the child to design only from the brief in its
   prompt (the goal, the success outcomes and the hard invariants the caller names) and to read no repository file,
   document or command output even when its host allows it.
   `packages/devkit-docs/tests/integration/bundles/docs/`.
3. **Moonshot return**: [planned] The `moonshot` contract MUST direct the child to take an unreasonably ambitious
   stance and return one alternative design with the assumptions it relies on, as a reference input to the caller
   with no delivery authority: it modifies nothing and its return is never a deliverable.
   `packages/devkit-docs/tests/integration/bundles/docs/`.

## CAP-DOCS-document-model

Non-rule change in "Document asset distribution": the list of what `docs:core` owns gains "the `moonshot` subagent"
after the generic development subagents, citing `CAP-DIST-agent-projections`. No rule changes.

## CAP-DLV-proposal-planning

New rules after `CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`. The Planning runner is the
Host in `direct` mode or the `planning-worker`; the runner nests the `moonshot` call (Host → worker → `moonshot`).

1. **Moonshot in Planning**: [planned] WHEN a proposal's first Planning turn runs, at every `activity-effort`, the
   Planning runner MUST spawn `moonshot` with a brief of the proposal's goal, success outcomes and hard invariants
   (secrets, destructive operations and published compatibility contracts), or record a one-line reason for skipping
   it in that turn's `worker` summary. Review only: no gate or rule check enforces it.
2. **Moonshot on request**: [planned] `spec` and `session` depth work MUST run `moonshot` only on the user's request.
   Review only.
3. **Divergence classes**: [planned] WHEN `moonshot` returns, the Planning runner MUST classify each divergence between
   its design and the Planning design as rule-forced (an existing rule produced the difference), lacked context (the
   moonshot missed a fact), no better (the moonshot had the facts and no rule forced the choice, but its idea is not
   better) or genuinely better. Pending Q-divergence; the settled-as-is alternative drops "no better".
   Review only.
4. **Raised divergences**: [planned] WHEN a divergence is rule-forced, or genuinely better and blocked by a rule, the
   Planning runner MUST put it in the user question round with three options: keep the rule, a one-off exception
   stated in the review or final report, or an ADR revision candidate through a new ADR with `supersedes`; a genuinely
   better divergence no rule blocks becomes a Planning decision in `proposal.md`, shown at `plan-accept`. Pending
   Q-divergence; the settled-as-is alternative puts every genuinely better divergence in the question round with the
   three options. Review only.
5. **Moonshot record**: [planned] WHEN a Planning turn runs `moonshot`, the Planning runner MUST save its return and
   the divergence classification as one material in the proposal's `materials/` that ends with the line
   `divergences <n>, raised <m>, adopted <k>`, adding `isolation: brief only` when the host status is not `native`;
   the turn that folds the answers sets `<k>`. Review only.
6. **Undocumented context**: [planned] WHEN a lacked-context divergence rests on a fact the Living Spec does not hold,
   the Planning runner SHOULD record it as feedback in that run's feedback sweep. Pending Q-undocumented-context;
   the declined alternative removes this draft. Review only.

## Companion changes outside the Living Spec

Development keeps these in step with the drafts: the `planning` reference and `planning-worker` contract of the
`spec` bundle (the Planning step that spawns `moonshot`, classifies and records), and the devkit-docs package README
list of what `docs:core` ships.

## Design, domain and operations impact

- **Design**: unaffected. `DESIGN-proposal-handoff` moves `materials/` unchanged and the moonshot material is an
  ordinary material; no design document describes subagent contents or Planning consultations.
- **Domain**: unaffected. `DOMAIN-delivery-relationships` gains no entity or relation: the run record is a line in a
  material, not a record kind.
- **Operations**: unaffected. `OPS-distribution-sync` already covers projecting a subagent and an `unsupported` host
  status; the moonshot adds no refusal path.
- **Architecture**: unaffected. `ARCH-05-4-distribution-components` names the `docs` bundle's subagents only as a
  class.
