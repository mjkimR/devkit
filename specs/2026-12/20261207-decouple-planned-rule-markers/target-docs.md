---
id: PROP-decouple-planned-rule-markers-target
title: Planned rule marker decoupling target blueprint
summary: "Plans the Living Spec changes that make bare [planned] the only planned marker, drop work IDs from rule records, references and lookups, add non-blocking planned-inventory notices, keep proposal rule drafts in target-docs until Development, and allow Doc-first planned authoring at session depth."
status: draft
proposal: SPEC-decouple-planned-rule-markers
created_at: 2026-12-07
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/steering/glossary.md
---

# [PROP-decouple-planned-rule-markers-target] Planned rule marker decoupling target blueprint

This is the future contract for `SPEC-decouple-planned-rule-markers`. The planned rules are written in the current
base syntax (this proposal retires it; Development rewrites them with the rest):

- `CAP-DOCS-document-model` section 3.4 rule 10 and section 3.6 rules 11-13;
- `CAP-DOCS-contract-evidence` section 3.3 rule 11, section 3.4 rule 11 and section 3.5 rule 16;
- `CAP-GOV-spec-rules` section 3.18 rule 5;
- `CAP-DLV-delivery-workflows` section 3 rules 18-20;
- `CAP-DLV-proposal-planning` section 3 rule 22.

The rest below is the non-rule change, the removals, the guidance and code inventory, and the migration Development
makes. Decisions: `ADR-bare-planned-markers`, `ADR-blueprint-held-direction`. Evidence: historical Git `4cd1d314181b9f6827f165cbe196ee51d827a100:docs/proposals/PROP-decouple-planned-rule-markers/envelopes/scout-01.yaml`,
historical Git `4cd1d314181b9f6827f165cbe196ee51d827a100:docs/proposals/PROP-decouple-planned-rule-markers/envelopes/scout-02.yaml`, `docs/materials/2026-12/20261207-decouple-planned-rule-markers/options.md`.

## Before and after

| Need | Before | After |
| --- | --- | --- |
| Write a rule that is not built yet | `[planned: <PROP or SPEC ID>]`; needs an existing work item | Bare `[planned]`; any task, no work item |
| A proposal's new or changed rules during Planning | Planned rules in the owner capability files on `plan-<slug>` | Rule drafts in the proposal's `target-docs.md`; capability files untouched |
| See which open work targets a document | `devkit docs refs <work ID> --direction in`, `work`/`work_status` on `devkit docs show` | The document-level active-work overlay of `SPEC-active-work-cli-overlay` |
| Handoff | Rewrites planned markers `PROP-<slug>` to `SPEC-<slug>` in capability files | No capability file changes (other ID rewrites unchanged) |
| Planning worker scope | Proposal directory plus `targets` capability files (`planned-rules`) | Proposal directory |
| Doc-first design without code | Raises the depth to `spec` | Allowed at `sdd-session` depth |
| Stale planned rule | `SPEC_PLANNED_WORK_ENDED` when the named work ended | `RULE_PLANNED_LINKED` (a counted test), `SPEC_PLANNED_DOCUMENT_LIVE` (entrypoints exist), `SPEC_PLANNED_INVENTORY`, `spec-sync` and drift review |
| Legacy `[planned: <ID>]` | Valid | Malformed planned marker: still `planned`, `SPEC_PLANNED_MALFORMED` |

## `CAP-DOCS-document-model`

- When the planned rules land: delete **Rule markers**, **Marker lookalikes**, **Marker record** and **Parse memo**,
  give each replacement the replaced rule's name and position (rule IDs `rule-markers`, `marker-lookalikes`,
  `marker-record` and `parse-memo` stay) and drop the `Replaces` sentences.
- Remove section 3.3 rule 8 **Marker references** (a marker yields no reference).
- Section 4.2: drop `marker` from the reference record. Section 4.4: `Rule` records list `slug`, `name`, `line`,
  `end_line`, `marker`, `malformed`; drop "`Reference.marker` flags a marker reference".
- Frontmatter `summary` and section 2 In-Scope: "planned and partial markers" without a work reference.
- Assumption: `SPEC-opt-in-contract-evidence` retires `[review]` before this Development; if it has not, the
  delivered **Rule markers** and **Marker lookalikes** keep their `review` sentences and keyword unchanged.

## `CAP-DOCS-document-lookup`

- Section 4 JSON table, `refs` row: drop `marker` from `references` (a marker yields no reference). Code:
  `packages/devkit-docs/src/devkit_docs/features/documents/usecases/browse.py` serializes `Reference.to_dict`.
- `SPEC-active-work-cli-overlay` also changes this document (its overlay); whichever lands second keeps the other's
  change and applies only its own.

## `CAP-DOCS-contract-evidence`

- When the planned rules land: delete **Status in the report** and **Rule text as written**, rename their
  replacements to those names at their positions (IDs stay) and drop the `Replaces` sentences; **Planned rule with a
  counted test** stays new in section 3.4.
- Section 4.3: drop `work=<ID|->` from `[RULE_EVIDENCE: ...]`. Section 4.4: drop `work=` and `work_status=` from
  `[RULE_STATUS: ...]`. Section 4.5: drop `"work"` and `"work_status"` from the JSON. Section 4.6: `RULE_PLANNED_LINKED`
  never changes the exit. Section 4.7: add `RULE_PLANNED_LINKED` (`NOTICE`,
  `devkit_docs.features.evidence.models.errors.RulePlannedLinkedNotice`): a `planned`-marked rule with a counted test
  (3.4 rule 11); `[TARGET]` is `<path>:<line>`. Section 5 example: drop `work=-` and `"work": null`.
- Token names follow `SPEC-opt-in-contract-evidence` (its `linked`/`unlinked` replacement of `implemented` and
  `unverified`); the planned rule names no token, so it holds under either name set.

## `CAP-GOV-spec-rules`

- When rule 5 lands: delete **Planned rule notices**, rename **Planned inventory notices** to it at position 2 (ID
  `planned-rule-notices` stays) and drop the `Replaces` sentence.
- Remove section 3.18 rule 1 **Marker references never block** and rule 3 **Open work is silent**; renumber
  **Never blocking** after rule 2. The section lead names planned and partial markers and planned documents.
- `SPEC_REVIEW_MALFORMED` follows `SPEC-opt-in-contract-evidence` (it retires the code); if it is still emitted when
  this Development starts, rule 2 keeps it.

## `CAP-DLV-delivery-workflows`

- When rule 18 lands: delete rule 13 **A session has no unit and no artifacts** and move the replacement to its
  position under the old name (ID `a-session-has-no-unit-and-no-artifacts` stays). Rules 19 and 20 stay new.
- Rule 15 (**`activity-effort` sets the review, never the floor**): planned rule 20 states the selection change;
  when it lands, rule 15's `spec-sync` evidence sentence selects "each
  rule the change adds or replaces from its blueprint drafts and each rule whose `[planned]` marker it removes"
  instead of "each rule whose `[planned: <ID>]` marker the change removes", so blueprint-held direction keeps the
  check (`ADR-blueprint-held-direction` clause 5). `SPEC-opt-in-contract-evidence` rewrites the same sentence;
  whichever lands second keeps the other's wording and applies only this selection change. If that proposal has
  retired the check, nothing remains to change here; the next `spec-sync` reconcile names that.

## `CAP-DLV-proposal-planning`

- When rule 22 lands: delete rule 17 **Planning writes planned rules** and move the replacement to position 17 (ID
  `planning-writes-planned-rules` is replaced by `planning-drafts-rule-changes-in-the-blueprint`; update its
  citations, `rg 'planning-writes-planned-rules'`).
- Rule 13 is unchanged: its restore before a decomposition return still applies to a Planning branch that holds
  legacy planned rules, and restores nothing otherwise; its citation "(rule 17)" names the replacement once it moves
  to position 17.
- Rule 9 is unchanged: its legacy clause ("what the merged Planning branch changed outside the proposal directory,
  planned rules included") still describes a branch merged before this change.
- Section 4.1 layout comment and the paragraph after it: `target-docs.md` holds the proposal's rule drafts and the
  non-rule Living Spec changes. Section 4.4: `targets` lists every Living Spec file the proposal changes.

## `CAP-DLV-delivery-roles`

- Role table, `planning-worker` row, Writes: "the proposal directory and a new follow-up draft proposal, in its
  `plan-` worktree, committed".
- Section 4.2 Scope: "a Planning proposal directory" with no `planned-rules` source; drop the sentence that cites
  `ADR-planned-direction-placement`; add that a Planning turn restoring capability files to their merge-base content
  is covered by an explicit `--scope` naming the proposal directory and those files.

## `CAP-DLV-drift-reconciliation`

- Section 3 item 2: replace "It MUST read a rule marked `[planned: <ID>]` as accepted direction, not drift." with: it
  MUST read a rule marked `[planned]` or a document with `status: planned` as direction, not drift, and MUST report as
  a finding one whose behavior the implementation already shows (a stale marker); entrypoints and Git age only
  select candidates. These items are unnamed, so they carry no planned marker.
- Item 3's coverage-gap sentence follows `SPEC-opt-in-contract-evidence`.

## Use case, architecture and glossary

- `UC-plan-and-hand-off-a-proposal` step 3: Planning writes each capability rule the proposal adds or changes as a
  rule draft in the blueprint and lists its file in `targets`; no `[planned: PROP-<slug>]`.
  Scenario 9 and step 5a are unchanged.
- `ARCH-04-1-ecosystem-boundaries` Planning Worker row: writes the proposal Unit and a new follow-up draft; forbids
  modifying files outside the proposal Unit, except restoring a capability file to its merge-base content (a
  decomposition return or the legacy migration turn).
- `docs/steering/glossary.md`: add **Planned rule**: "A capability rule marked with a bare `[planned]`: direction not
  built yet, implemented only when a task scopes it in; it names no work item." Owner `CAP-DOCS-document-model`.
  **Rule status** keeps its list (token changes belong to `SPEC-opt-in-contract-evidence`).

## Decisions

- At handoff the PADRs become ADRs. Each earlier ADR gains its partial-supersession pointer, repeating the
  statement text: `ADR-rule-markers`, `ADR-computed-rule-status`, `ADR-rule-show` (from `ADR-bare-planned-markers`)
  and `ADR-planned-direction-placement`, `ADR-discard-rejected-planning` (from `ADR-blueprint-held-direction`).
- `SPEC-active-work-cli-overlay` also supersedes part of `ADR-rule-show` (its overlay); this proposal's statement
  names only clauses 3, 8 and 9 and their `work`/`work_status` fields.

## Guidance (bundle text)

- docs bundle: `AGENTS.md` (constitution line "Only a capability rule marked `[planned: <work ID>]`"),
  `instructions/capability-writing.md` (Planned section: bare `[planned]`, no work ID), `templates/capability.md`,
  `instructions/living-spec-writing.md` where it names the marker, `rules/document_reference/guide.md` (drop the
  marker-reference exemption).
- spec bundle: `AGENTS.md.jinja` §2 (base convention: planned rules name no work; rule 19 wording) and §4 ("a needed
  Living Spec change raises it to `spec`", with the Doc-first exception of rule 18); `workflows/sdd-session-feature.md`
  (the raise sentence); `skills/spec/references/planning.md` (step 1 restore, step 3 rule drafts in `target-docs.md`,
  cite a dependency's planned direction by proposal ID only in drafts); `subagents/planning-worker.md.jinja` (write
  boundaries); `skills/spec-sync/SKILL.md` (rule 20 instead of `devkit docs refs SPEC-<slug> --direction in`);
  `subagents/reconcile-reviewer.md` (rule 20 P2 check); `skills/spec/references/depth-and-close.md`,
  `references/proposals-catalog.md`, `references/backlog.md.jinja`, `subagents/decomposer.md`,
  `skills/spec-delegate/references/payload.md` (each `refs PROP-` lookup of planned rules and each planned-rule
  restore or deletion); `skills/spec-plan`, `spec-specify`, `spec-review` where they name `[planned: <ID>]`.
- catalog `maintenance` bundle: `playbooks/drift-reconciliation.md` lines 25-31, as `CAP-DLV-drift-reconciliation`
  above.
- Run `uv run devkit get-context authoring` before editing these assets.

## Code (from historical Git `4cd1d314181b9f6827f165cbe196ee51d827a100:docs/proposals/PROP-decouple-planned-rule-markers/envelopes/scout-01.yaml`)

- `devkit-docs` `features/documents/`: `models/rules.py` (grammar: bare `[planned]` valid, argument malformed, no
  work capture), `models/model.py` (`Rule.work`, `Reference.marker` removed), `models/parse.py` (no marker
  reference), `repositories/memo.py` (`FORMAT_VERSION` 4, field lists), `usecases/browse.py` (`refs` JSON).
- `devkit-docs` `features/evidence/`: `usecases/show.py` (`work`, `work_status`, `_work_status` removed;
  `RULE_PLANNED_LINKED`), `usecases/report.py`, `cli/show.py`, `cli/commands.py`, `models/errors.py`
  (`RulePlannedLinkedNotice`).
- `devkit-docs` `features/governance/usecases/document_reference.py`: drop the `ref.marker` exemption.
- `devkit-spec` `features/governance/usecases/hygiene.py` and `base/errors.py`: retire `SPEC_PLANNED_WITHOUT_WORK`
  and `SPEC_PLANNED_WORK_ENDED`; add `SPEC_PLANNED_MALFORMED`, `SPEC_PLANNED_DOCUMENT_LIVE`,
  `SPEC_PLANNED_INVENTORY`; the entry point name `spec-planned-rules` is unchanged.
- `devkit-spec` `features/worker/usecases/inputs.py`: remove the `planned-rules` branch (`parse_targets` stays for
  reconcile).
- `devkit-spec` `features/proposals/usecases/scaffold.py`: the scaffolded `target-docs.md` text asks for rule drafts
  instead of planned rules in owner documents.
- Tests: `packages/devkit-docs/tests/` (marker, memo, evidence, show, document-reference rule),
  `packages/devkit-spec/tests/` (`test_hygiene.py`, `test_worker_inspect.py`, the marker case of
  `test_proposal_handoff.py` becomes "handoff changes no capability file"), `packages/devkit-catalog/tests/` if a
  playbook text test names the marker.
- No feature edge changes (`.devkit/architecture.toml`); `RULE-cli-contract` and `devkit_agt` are unchanged.

## Migration

- On the Development base, rewrite to `[planned]` each `[planned: <ID>]` capability marker whose ID names no open
  proposal or spec (this proposal's own markers are delivered and removed). A marker naming an accepted proposal or
  an open spec stays as written: it still reads as `planned`, raises `SPEC_PLANNED_MALFORMED` whose `[FIX]` defers
  to that work, and that work's `spec-sync` (rule 20) or close settles it. Its handoff no longer rewrites it,
  because a marker yields no reference; `rg '\[planned: (PROP|SPEC)-<slug>\]'` finds it.
- Guidance (`spec` skill `references/planning.md` and the Planning payload of `spec-delegate`): a Planning branch
  still open when this lands, on its first turn after a refresh that brings this change, moves each of its
  `[planned: PROP-<slug>]` rules into a `target-docs.md` draft and restores those capability files to the merge base
  (the existing step-1 restore mechanic). For that one turn the Host's payload names those capability files as an
  explicit write scope beside the proposal directory, and the turn's `devkit spec worker inspect` runs with
  `--scope` naming both, so the restore is in scope although the `planned-rules` source is gone.
- Guidance (`references/depth-and-close.md`): a supersede or abandon close of an accepted proposal, or an abandon of
  a spec started before this change, deletes the legacy rules whose marker names it, found by `rg` instead of
  `devkit docs refs`. No blocking check changes.

## Formal responsibility impact

- Design: `DESIGN-proposal-handoff` is unaffected; its "planned" wording is about planned file paths, and the
  handoff steps it describes do not change (the marker rewrite was the generic ID rewrite).
- Domain: `DOMAIN-delivery-relationships` and `DOMAIN-feedback-lifecycle` are unaffected; neither names planned
  markers or the Planning write scope (`rg` at the Planning head).
- Operations: no OPS document covers markers, hygiene or Planning (`docs/operations/` lists five unrelated documents).
- Architecture: `ARCH-04-1-ecosystem-boundaries` Planning Worker row (above) is the only statement; owner
  `CAP-DLV-delivery-roles`.
- `UC-keep-the-living-spec-consistent` and `docs/development/reference/rules.md` are unaffected: neither names
  planned markers, their hygiene codes or `RULE-cli-contract` behavior this proposal changes.
