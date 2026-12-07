---
id: SPEC-promoted-adr-draft-citations
title: Repair promoted ADR draft citations when rules land
summary: 'Close FB-promoted-adr-keeps-draft-citations-after-landing: make Development repair a promoted ADR''s citations of rule drafts into landed rule IDs, and correct the auto-memory wording in ADR-brief-only-moonshot-subagent.'
status: in-progress
created: 2026-12-07
related_capabilities: [CAP-DLV-proposal-planning]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-promoted-adr-draft-citations] Repair promoted ADR draft citations when rules land

## 1. Problem Statement & Motivation

Planning writes each capability rule a proposal adds or changes as a rule draft in `target-docs.md`, and a PADR cites
such a draft by its bold name and owner document ("the **Name** draft for `CAP-<AREA>-<slug>`"), because the draft's
slug becomes a rule ID only when Development writes it. Handoff promotes the PADR to an ADR under `docs/decisions/`.
Development then writes each delivered draft into its owner capability under a `<CAP ID>#<slug>` rule ID
(`CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`), but no instruction tells it to repair
the promoted ADR, and the Host's Development payload does not admit the ADR as a write path. The ADR keeps citing
drafts that no longer exist as drafts, and `devkit docs refs` cannot connect its decision to its rules.
`SPEC-moonshot-designer` hit this; `SPEC-moonshot-isolation-criterion` repaired that instance by hand and left the gap
open as `FB-promoted-adr-keeps-draft-citations-after-landing`.

The same ADR, `ADR-brief-only-moonshot-subagent`, also says in its Consequences that the user's auto memory "may
still reach" the Claude Code moonshot subagent. `MAT-moonshot-live-isolation-probe` records that a subagent that is
not a fork never receives auto memory, that the git status snapshot does reach it, and that managed policy files
still load under `omitClaudeMd`.

## 2. User Stories

- **US-1**: As a Development worker landing rule drafts from a handed-off proposal, I want `spec-sync` to tell me to
  repair the promoted ADR's draft citations, so that the ADR's restatement trace resolves to the landed rules.
- **US-2**: As a Host building a Development payload for a handed-off spec, I want `spec-delegate` to tell me to admit
  each promoted ADR that cites rule drafts as an exact reference-repair-only write path, so that the worker may make
  that repair.
- **US-3**: As a reader of `ADR-brief-only-moonshot-subagent`, I want its Consequences to state which context sources
  reach the Claude Code subagent as the probe and the documentation established, so that I do not act on a disproven
  uncertainty.

## 3. Non-Goals

1. **Scope Excluded**: No CLI or rule check rewrites or detects draft citations; the repair stays an instruction to
   the worker, since the feedback's deterministic-rewrite alternative would need new tooling.
2. **Scope Excluded**: No capability rule changes; the repair is operational detail under
   `CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint` and the constitution's allowance of
   reference repairs to an existing ADR.
3. **Scope Excluded**: The decision of `ADR-brief-only-moonshot-subagent` stays unchanged, including its statement
   that a Development live check decides whether the `claude-code` row stays `native`; no other ADR changes.
4. **Scope Excluded**: Planning's citation form for drafts (the `spec` skill's `references/planning.md`) stays
   unchanged.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] spec-sync repairs promoted ADR citations of delivered drafts

- **Given** the `spec-sync` skill source at
  `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md` after this change
- **When** a reader reads the `Rule drafts` item of step 1
- **Then** it directs, for each ADR whose `proposal:` names this spec, rewriting every citation of a draft the item
  writes ("the **<Name>** draft for `CAP-<AREA>-<slug>`") to the written rule's `<CAP ID>#<slug>` ID, changing no
  decision text, and listing the ADR as a `reconcile.md` target
- **And** `uv run devkit rules check --phase hygiene` on that file exits `0`.

### [AC-02] spec-delegate admits the promoted ADR as a reference-repair-only write path

- **Given** the `spec-delegate` payload reference at
  `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md` after this
  change
- **When** a reader reads its Workers section
- **Then** one item, beside the existing rewording-only item for a partly superseded ADR, directs the Host to add each
  ADR the handoff promoted that cites a rule draft as an exact reference-repair-only write path
- **And** `uv run devkit rules check --phase hygiene` on that file exits `0`.

### [AC-03] The ADR's memory wording matches the evidence

- **Given** `ADR-brief-only-moonshot-subagent`
- **When** `rg -n "auto memory" docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md` runs
- **Then** it exits `0`, and the Consequences bullet it finds states that auto memory never reaches a subagent that
  is not a fork, that managed policy files still load under `omitClaudeMd` and that the git status snapshot reaches
  the subagent, citing `MAT-moonshot-live-isolation-probe`
- **And** `git diff 2bdfc30bc -- docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md` changes only that
  Consequences bullet.

### [AC-04] The feedback is resolved

- **Given** `FB-promoted-adr-keeps-draft-citations-after-landing`
- **When** this spec completes
- **Then** its frontmatter reads `status: resolved` and it ends with a Disposition naming
  `SPEC-promoted-adr-draft-citations`, the outcome and the verification evidence.

### [AC-05] Repository checks pass

- **Given** the final head of this spec
- **When** `uv run devkit rules check --ci --base 2bdfc30bc` and `uv run devkit sync --check` run
- **Then** both exit `0`.

## 5. Source feedback

- `FB-promoted-adr-keeps-draft-citations-after-landing`: resolved by this spec (AC-01, AC-02, AC-04), through the
  feedback's payload-admission procedure combined with a `spec-sync` instruction instead of a deterministic rewrite.

## 6. Assumptions

- The handoff rewrites a promoted ADR's `proposal:` from `PROP-<slug>` to `SPEC-<slug>`, so `proposal:` naming the
  spec identifies the ADRs its handoff promoted (as in `ADR-brief-only-moonshot-subagent`).
- A draft written as a `[planned]` rule also gets a `<CAP ID>#<slug>` ID, so the repair applies to both outcomes of
  the `Rule drafts` item.
- The ADR's Consequences bullet keeps "a Development live check decides whether that row stays `native`": the
  decision names that check, and its outcome lives in `CAP-DIST-agent-projections`.
- No existing test pins the edited skill passages, so no test changes; the guidance is verified by reading and the
  hygiene check.
