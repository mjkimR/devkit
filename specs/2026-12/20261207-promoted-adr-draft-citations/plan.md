---
id: PLAN-promoted-adr-draft-citations
spec: SPEC-promoted-adr-draft-citations
---

# Technical Plan: `SPEC-promoted-adr-draft-citations` Repair promoted ADR draft citations when rules land

## 1. Architecture Overview & Impact

- Target Area: the spec bundle's `spec-sync` skill and `spec-delegate` payload reference, one ADR's Consequences
  bullet and the source feedback. No code, CLI, rule check or capability rule changes.
- Owning contract: `CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint` states that Development
  writes each delivered draft into its owner document; the constitution's Living Spec and Scope section allows a
  reference repair to an existing ADR without changing its decision. The new guidance is operational detail under
  both, so no capability rule is drafted.
- Formal documents: design, domain and operations are unaffected; the change edits agent guidance text and one ADR
  sentence, and no `DESIGN-`, `DOMAIN-` or `OPS-` document describes `spec-sync` or payload wording.
- Sync: the edited files are bundle sources the project selects, so `devkit sync` rewrites their managed copies under
  the ignored `.devkit/managed/` and may update `.devkit/installation.json`; each tracked output is committed.

## 2. Component Breakdown & Interface Contracts

- `skills/spec-sync/SKILL.md`, step 1 `Rule drafts` item: add one directive. In each ADR whose `proposal:` names this
  spec, rewrite each citation of a draft the item writes ("the **<Name>** draft for `CAP-<AREA>-<slug>`") to the
  written rule's `<CAP ID>#<slug>`, change no decision text, and list the ADR as a `reconcile.md` target. Placing it
  in the item that writes the drafts ties the repair to the moment the IDs come into existence.
- `skills/spec-delegate/references/payload.md`, Workers section: add one item after the rewording-only item, modelled
  on it: if an ADR the handoff promoted cites a rule draft of the spec's blueprint, add that ADR as an exact
  reference-repair-only write path.
- `docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md`, Consequences: replace the memory bullet's
  "may still reach" with the established facts and cite `MAT-moonshot-live-isolation-probe`; keep the live-check
  clause.
- `FB-promoted-adr-keeps-draft-citations-after-landing`: set `status: resolved` and append a Disposition at
  `living-spec-draft`.

## 3. Verification & Test Plan

- AC-01, AC-02: read the edited passages; `uv run devkit rules check --phase hygiene <file>` on each edited bundle
  file; the agent-asset-writing self-containment `rg` on both files reports only placeholders.
- AC-03: `rg -n "auto memory" docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md` and
  `git diff 2bdfc30bc -- docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md`.
- AC-04: read the feedback frontmatter and Disposition.
- AC-05 and the payload checks: `just lint-check`, `just check`, `just test-affected --base 2bdfc30bc` (existing
  guidance tests pin other passages of both files), `uv run devkit rules check --ci --base 2bdfc30bc`,
  `uv run devkit sync --check`.
