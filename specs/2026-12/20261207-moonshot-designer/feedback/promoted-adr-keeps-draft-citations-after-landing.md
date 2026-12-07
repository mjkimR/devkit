---
id: FB-promoted-adr-keeps-draft-citations-after-landing
title: A promoted ADR keeps citing rule drafts by bold name after Development lands them as rule IDs
scope: repo
kind: suggestion
category: docs-mismatch
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-promoted-adr-keeps-draft-citations-after-landing] A promoted ADR keeps citing rule drafts by bold name after Development lands them as rule IDs

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: Planning's PADR cites the rules it restates as "`CAP-<AREA>-<slug>` the **Name** draft",
  because a draft slug is not yet an ID. Handoff promotes the PADR to `docs/decisions/`. Development lands each
  draft as a rule with a real `<CAP ID>#<slug>` ID, but `docs/decisions/` is outside its write scope, so the ADR's
  restatement trace keeps naming drafts that no longer exist as drafts.
- **Proposed Procedure**: Either let the Development payload admit the promoted ADR as an exact link-repair-only
  write path for its restatement trace, or have `spec-sync` (or integration) rewrite "the **Name** draft" citations
  in an ADR whose `proposal:` is the landing spec to the landed rule IDs.
- **Expected Benefit**: The ADR's Decision Outcome trace resolves to rules through `devkit docs refs`, as for ADRs
  written after the rules exist.
- **Cost & Risk**: A small scope admission or a deterministic rewrite; the decision text itself stays unchanged.
- **Attempted**: Not attempted here; `docs/decisions/` was denied except for handoff-notice link repair.
  `SPEC-moonshot-isolation-criterion` later repaired this instance in `ADR-brief-only-moonshot-subagent` by hand; the
  `spec-sync` gap remains.

## Diagnostic Details

- **Reproduction**: Read the Decision Outcome of `ADR-brief-only-moonshot-subagent` after `SPEC-moonshot-designer`
  landed `CAP-DIST-agent-projections#moonshot-subagent` and `CAP-DLV-proposal-planning#moonshot-brief`.
- **Expected / Actual**: Expected rule-ID citations; actual "the **Moonshot subagent** draft (MUST)".
- **Versions**: worktree of `SPEC-moonshot-designer` after its reconcile.
- **Conditions**: Any proposal whose PADR restates rules drafted in its own blueprint.
- **Workarounds Attempted**: not attempted.
- **Related Assets**: `CAP-DLV-proposal-planning#planning-drafts-rule-changes-in-the-blueprint`, the `decision-writing`
  instruction (restatement trace).

## Evidence

```text
docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md:49:  whole contract. → `CAP-DIST-agent-projections` the **Moonshot subagent** draft (MUST)
docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md:64:  Planning decision. → `CAP-DLV-proposal-planning` the **Divergence routing** draft (MUST)
```
- **Disposition**: `SPEC-promoted-adr-draft-citations`: the `spec-sync` skill's `Rule drafts` item now directs rewriting each citation of a draft it writes, in every ADR whose `proposal:` names the spec, to the written rule's `<CAP ID>#<slug>` ID as a reference repair listed as a `reconcile.md` target, and the `spec-delegate` payload reference's Workers section directs the Host to add each promoted ADR that cites a rule draft as an exact reference-repair-only write path; verified by `devkit rules check --phase hygiene` on both bundle files, `devkit rules check --ci` and the spec's independent code review.
