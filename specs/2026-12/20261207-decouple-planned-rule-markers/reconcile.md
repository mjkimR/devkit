---
reconcile_id: REC-decouple-planned-rule-markers
status: resolved
targets:
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-bare-planned-markers.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-blueprint-held-direction.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
formal_docs:
  design: "none: DESIGN-proposal-handoff describes the handoff steps, whose generic ID rewrite is unchanged; its planned wording names planned file paths, and a marker simply no longer yields a reference to rewrite"
  domain: "none: DOMAIN-delivery-relationships and DOMAIN-feedback-lifecycle name neither rule markers nor the Planning write scope; no entity, state or transition changes"
  operations: "none: no OPS document routes rule markers, planned hygiene, evidence lookups or Planning scope (the five cover assignment attention, distribution sync, host hook dispatch, MCP runtime refusals and search mode routing); each new notice carries its own fix"
---

# Reconciliation: `SPEC-decouple-planned-rule-markers`

## Contract comparison

The targets follow the diff `1890d87ff..HEAD`; the blueprint is `PROP-decouple-planned-rule-markers-target`. Every
planned rule marked with this spec was delivered, and the replaced rules were deleted with their replacements taking
the replaced names and positions, so the rule IDs `parse-memo`, `rule-markers`, `marker-lookalikes`,
`marker-record`, `status-in-the-report`, `rule-text-as-written`, `planned-rule-notices` and
`a-session-has-no-unit-and-no-artifacts` stay.

- `CAP-DOCS-document-model`: section 3.6 rules 8 to 10 (**Rule markers**, **Marker lookalikes**, **Marker record**)
  match `packages/devkit-docs/src/devkit_docs/features/documents/models/rules.py` (`_marked`: a bare keyword
  bracket is valid, any text inside it malformed; `MarkerSpan` holds the bracket offsets, to the line end without a
  closing `]`) and `models/parse.py` (body references inside a marker span are dropped); `models/model.py` has no
  `Rule.work` and no `Reference.marker`. Section 3.4 rule 3 **Parse memo** matches `repositories/memo.py`
  (`FORMAT_VERSION = 4`, six-item rule entries, nine-item reference entries). Section 3.3 rule 8 **Marker
  references** is removed; sections 2, 4.2 and 4.4 follow the blueprint. Rule 9 states the line-end extent of a
  bracket without `]`, which the planned text left open.
- `CAP-DOCS-contract-evidence`: section 3.3 rule 6 and section 3.5 rule 7 drop `work`/`work_status`, matching
  `features/evidence/usecases/report.py`, `usecases/show.py` (`_work_status` removed) and `cli/`; section 3.4 rule 6
  **Planned rule with a counted test** matches `services/status.py` (`planned_linked`) and
  `models/errors.py` (`RulePlannedLinkedNotice`, `NOTICE`): evidence computes it over the filtered selection before
  paging, show per rule argument with a collection. Sections 4.3 to 4.7 and the section 5 example follow the
  blueprint.
- `CAP-DOCS-document-lookup`: the 4 `refs` row has no `marker`, matching `Reference.to_dict`.
- `CAP-GOV-spec-rules`: section 3.18 **Planned rule notices** (rule 1) matches
  `packages/devkit-spec/src/devkit_spec/features/governance/usecases/hygiene.py` (`planned_rules`, `_entrypoints`)
  and `base/errors.py` (`PlannedMalformedNotice`, `PartialMalformedNotice`, `PlannedDocumentLiveNotice`,
  `PlannedInventoryNotice`); `PlannedWithoutWorkNotice` and `PlannedWorkEndedNotice` are gone. **Marker references
  never block** and **Open work is silent** are removed and **Never blocking** is rule 2. The rule states the
  Living Spec kind, the trimmed case-insensitive status and the inventory's empty target, which the planned text
  left open (spec assumptions 2 and 3). The section 3.3 `RULE-document-reference` bullet now says marker text is no
  reference (`features/governance/usecases/document_reference.py` dropped its `ref.marker` exemption).
- `CAP-DLV-delivery-workflows`: rule 13 (session Doc-first lane) and rules 18 and 19 (planned as 19 and 20, renumbered after rule 13 took the
  replacement's place) lost their markers and match the
  spec bundle guidance (`AGENTS.md.jinja` §2 and §4, `workflows/sdd-session-feature.md`, `skills/spec-sync/SKILL.md`,
  `subagents/reconcile-reviewer.md`). Rule 19's last sentence ("the `spec-sync` evidence check of rule 15 MUST also
  select each rule the change adds or replaces from its blueprint drafts") was dropped: `SPEC-opt-in-contract-evidence`
  retired that check, rule 15 has none to extend (spec assumption 1), and the blueprint names this outcome.
- `CAP-DLV-proposal-planning`: rule 17 is **Planning drafts rule changes in the blueprint** (the planned rule moved to
  position 17 under its new name, the blueprint's rename; `rg 'planning-writes-planned-rules'` finds only a
  historical material). It matches `features/worker/usecases/inputs.py` (no `planned-rules` branch),
  `features/proposals/usecases/scaffold.py` (blueprint text) and the `planning`, `planning-worker`,
  `proposals-catalog` and `depth-and-close` guidance. Rules 9 and 13 are unchanged as the blueprint says; section 4.1
  and 4.4 follow the blueprint.
- `CAP-DLV-delivery-roles` (role table, section 4.2 scope), `ARCH-04-1-ecosystem-boundaries` (Planning Worker row),
  `CAP-DLV-drift-reconciliation` (section 3 item 2, matching the catalog `drift-reconciliation` playbook),
  `UC-plan-and-hand-off-a-proposal` (step 3) and the glossary (**Planned rule**) follow the blueprint.
- Decisions: the partial-supersession pointers on `ADR-rule-markers`, `ADR-computed-rule-status`, `ADR-rule-show`,
  `ADR-planned-direction-placement` and `ADR-discard-rejected-planning` were written at handoff and need no change.
  The clause arrows of `ADR-bare-planned-markers` and `ADR-blueprint-held-direction` now name the delivered rules
  (reference repair; the decisions are unchanged); clause 5's arrow notes that its evidence-check sentence has no
  carrier, because `SPEC-opt-in-contract-evidence` retired that check from rule 15 (spec assumption 1).

## Planned direction in the targets

Every `[planned]` rule and `status: planned` frontmatter in the target documents was inspected: the twelve planned
rules of this spec were delivered and their markers removed; no target holds another planned rule or a
`status: planned` frontmatter.

## Migration

`rg '\[planned: ' docs/capabilities` lists only the seven rules marked `[planned: PROP-living-spec-guidance-cleanup]`
in `CAP-HARN-agent-guidance` and `CAP-DLV-adaptive-development`, an accepted proposal: they stay as written (spec
assumption 5) and now read as malformed planned markers with `SPEC_PLANNED_MALFORMED` until that work settles them.
The marker form inside prose of the targets (`[planned: <ID>]` in code spans) is description, not a marker.

## Unaffected

- `UC-keep-the-living-spec-consistent` and `docs/development/reference/rules.md` name neither markers, their hygiene
  codes nor the evidence `work` fields.
- Package READMEs and `docs/development/` name no `work`/`work_status` field, `planned-rules` scope or retired code
  (`rg` at head).
- `CAP-DOCS-contract-evidence` section 3.5 rule 11 (**Active work beside markers**) still holds: the active-work items
  are computed independently of the marker, which no longer carries work.

## Entrypoints

`devkit spec entrypoints derive` proposed the cross product of the touched directories for the nine capability and
use case targets. None was written: the existing entrypoints already start the reading of each changed behavior
(`devkit_docs/features/documents/` on `CAP-DOCS-document-model`, `devkit_docs/features/evidence/` on
`CAP-DOCS-contract-evidence`, `devkit_spec/features/governance/usecases/hygiene.py` on `CAP-GOV-spec-rules`,
`devkit_spec/features/worker/cli/commands.py` on `CAP-DLV-delivery-roles`), and the other candidates are guidance,
test or unrelated package directories.

## Source feedback

None carried. `FB-backlog-draft-premises-unverified` (this bundle's `feedback/`) was observed by Planning about
Backlog drafting, is outside this change and stays open for Backlog.
