---
id: PLAN-moonshot-designer
spec: SPEC-moonshot-designer
---

# Technical Plan: `SPEC-moonshot-designer` Moonshot designer subagent for unanchored alternatives

Target Docs Blueprint: `PROP-moonshot-designer-target` (Living Spec targets for this plan and reconcile.md).

## 1. Constitution & Invariant Review

- `ADR-brief-only-moonshot-subagent` (accepted) is the decision this plan implements; nothing here changes it.
- `ADR-generic-subagents-in-docs-bundle`: the moonshot is not a generic subagent and takes no role file; it adds a
  fifth `docs` subagent beside the four generic ones, matching that ADR's driver of one subagent file per host
  permission set. `CAP-DIST-agent-projections#generic-subagents` keeps listing only the four generic subagents.
- `CAP-DIST-agent-projections` role contract format: `hosts.claude-code` already allows `tools` and `omitClaudeMd`,
  `status: unsupported` already emits no file, and `x-git-actions` is an extension key. No devkit-dist change.
- `CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`: Development writes each delivered draft
  into its owner document as a current rule.
- Constitution: no gate, check or `required` policy changes; the Planning rules are Review only by the user's
  decision. Bundle self-containment (`agent-asset-writing`): the new contract and the `spec` bundle text cite no
  repository document ID.
- None of the changes needs a new ADR.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `packages/devkit-docs/.../bundle/subagents/moonshot.md` | New subagent contract: host table and brief-only body. |
| `packages/devkit-docs/.../bundle/bundle.toml` | Registers the `moonshot` subagent asset and adds it to the `core` preset. |
| `packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py` | New projection and contract test (AC-01, AC-02). |
| `packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py` | The receipt assertion of the `docs` subagent set adds `moonshot`. |
| `packages/devkit-spec/.../skills/spec/references/planning.md` | First-turn moonshot step: brief, routing, record and counting details. |
| `packages/devkit-spec/.../subagents/planning-worker.md.jinja` | Spawns `moonshot` as a nested role with the brief only. |
| `packages/devkit-spec/.../skills/spec-delegate/SKILL.md` | `moonshot`: no inline substitution, brief only, on request outside proposal Planning, no envelope. |
| `docs/capabilities/distribution/CAP-DIST-agent-projections.md` | "Moonshot Subagent" subsection, host table, rule, entrypoint. |
| `docs/capabilities/documents/CAP-DOCS-document-model.md` | `docs:core` inventory gains the `moonshot` subagent. |
| `docs/capabilities/delivery/CAP-DLV-proposal-planning.md` | Rules 23 to 27: Moonshot in Planning, on request, brief, divergence routing, record. |
| Sync outputs | `.claude/agents/moonshot.md`, `.codex/agents/moonshot.toml`, `.claude/agents/planning-worker.md`, `.codex/agents/planning-worker.toml`, `.agents/agents/planning-worker.md`, the projected `spec-delegate` skills and `.devkit/installation.json`; `.devkit/managed/` copies are ignored. |

No new dependency, feature edge or package boundary. Design, domain, operations and architecture impact: unaffected,
as the blueprint states (`DESIGN-proposal-handoff` moves `materials/` unchanged; `DOMAIN-delivery-relationships`
gains no entity since the run record is a line in a material; `OPS-distribution-sync` already covers projecting a
subagent with an `unsupported` host; `ARCH-04-1-ecosystem-boundaries` and `ARCH-05-4-distribution-components` name
the `docs` bundle's subagents as a class).

## 3. Component & Interface Design

The contract frontmatter (normative for AC-01 and AC-02):

```yaml
role: moonshot
title: Moonshot (brief-only alternative designer)
description: Designs one ambitious alternative from the brief in its prompt alone and returns it with its assumptions.
x-git-actions: [read]
hosts:
  claude-code: {status: native, tools: [WebSearch, WebFetch], omitClaudeMd: true}
  codex: {status: emulated}
  antigravity: {status: unsupported}
```

The body is the whole contract: input is the prompt only (goal, success outcomes, hard invariants, stated
constraints); read no repository content; an ambitious, unorthodox stance; return status, one alternative design,
its assumptions and the invariants it was checked against; modify nothing and have no delivery authority.

Planning flow (Review only): the runner briefs `moonshot` on the first turn at `medium`/`high`, works its own
Planning in parallel, classifies each divergence before the `challenger` pass, routes rule-forced and rule-blocked
better divergences into the single question round, writes an unblocked better idea as a Planning decision, counts
the rest, and saves one material ending with `divergences <n>, raised <m>, adopted <k>`.

## 4. Error Handling & Edge Cases

- Host without the subagent (`docs` not selected, or Antigravity `unsupported`): the runner records a skip reason and
  never writes the alternative itself.
- A `low` Planning turn: questions only; the skip reason names the effort.
- A repeated run on the same proposal: the material name takes `-NN`.
- Nothing raised: `adopted` is `0`; raised but unanswered: `pending` until the fold.
- A brief pointing at repository content: the contract tells the child to design without it and name the gap as an
  assumption.

## 5. Verification & Test Plan

| AC | Verification |
| --- | --- |
| AC-01 | `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_moonshot_subagent.py packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py` |
| AC-02 | `test_moonshot_subagent.py` contract tests; `rg -n '\b(ADR\|PADR\|CAP\|UC\|UX\|ARCH\|SPEC\|PROP\|MS\|MAT\|FB)-[A-Za-z0-9]'` on the new contract reports nothing |
| AC-03 | `uv run devkit rules check` on the three capability files and the unit: 0 errors; `uv run devkit docs show CAP-DLV-proposal-planning#moonshot-record` resolves |
| AC-04 | Review of the three companion files; `uv run pytest packages/devkit-spec/tests/integration/bundles/spec` stays green |
| AC-05 | `uv run devkit sync`, then `uv run devkit sync --check` exit 0 |
| AC-06 | One spawn attempt of the projected `moonshot` from this session; result or reason recorded in `reconcile.md` |

Repository checks: `just lint-check`, the type check per `docs/development/setup.md`, `just test-affected` (keeping
its `mode=full` fallback) and `uv run devkit rules check --phase hygiene` on the new contract.
