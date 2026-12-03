---
id: PROP-planned-rule-markers-target
title: Planned rule markers target blueprint
summary: "Plans the Living Spec, bundle guidance and tool changes that add planned and partial markers to capability rules, move accepted direction into capability bodies and shrink target-docs.md."
status: draft
proposal: PROP-planned-rule-markers
created_at: 2026-12-03
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/collaboration/CAP-COLL-shared-artifacts.md
  - file: docs/capabilities/collaboration/CAP-COLL-work-scope-registry.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/distribution/CAP-DIST-in-repo-bundles.md
  - file: docs/usecases/governance/UC-keep-the-living-spec-consistent.md
  - file: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md
  - file: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md
  - file: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md
  - file: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/capability.md
  - file: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/AGENTS.md.jinja
  - file: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md
  - file: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/proposals-catalog.md
  - file: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja
  - file: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/depth-and-close.md
  - file: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md
  - file: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md
  - file: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md.jinja
---

# [PROP-planned-rule-markers-target] Planned rule markers target blueprint

This is the future contract for `PROP-planned-rule-markers`; the owner documents stay unchanged during this Planning
(the convention it introduces does not apply yet). Decisions: `PADR-rule-markers` (grammar, references, notices) and
`PADR-planned-direction-placement` (what goes into capability bodies, who writes and removes it). The rule grammar
builds on `PADR-capability-rule-ids` and `PADR-rule-references` of the accepted `PROP-capability-rule-ids`.
Capability IDs are those of this Planning head, after `SPEC-proposal-lifecycle-capability-split` split the former
proposal lifecycle capability into `CAP-DLV-proposal-authoring`, `CAP-DLV-proposal-acceptance` and
`CAP-DLV-proposal-handoff`.

## 1. Capabilities

| Capability | Change | Statement owner |
| --- | --- | --- |
| `CAP-DOCS-document-model` | In the capability-rule section that `PROP-capability-rule-ids` adds (`PADR-capability-rule-ids`): marker grammar, keywords, position, lookalikes, the rule record's `marker` and `work`, and that a marker never changes the slug. In the prose-reference rules: a valid ID in a `planned` marker is a body reference with `marker: planned`; 3.3 rule 4 (link labels) stays, and a bracket followed by `:` is never a marker. The 4.2 reference record lists `marker` (null otherwise). | `PADR-rule-markers` 1-7 |
| `CAP-DOCS-document-lookup` | The `refs` JSON reference keys (4.3) gain `marker`. `resolve` JSON `rules` items stay as `PADR-rule-references` defines them; exposing `marker` and `work` there is left to `PROP-rule-status-lookup`. | `PADR-rule-markers` 7 |
| `CAP-GOV-spec-rules` | `RULE-document-reference` never reports a marker reference; its fix still rewrites alias and handed-off targets in markers. A new "Planned rule hygiene" section: the `spec-planned-rules` `devkit.hygiene` extension, its three `NOTICE` codes (`SPEC_PLANNED_WITHOUT_WORK`, `SPEC_PLANNED_WORK_ENDED`, `SPEC_PARTIAL_MALFORMED`) with trigger, `[TARGET]` and the statuses that raise nothing. | `PADR-rule-markers` 7-8 |
| `CAP-DLV-proposal-planning` | Planning writes planned rules on its branch (`PADR-planned-direction-placement` 1, 3); the `target-docs.md` recommendation and body list shrink to the kept content (2), and `targets` is required when planned rules are written. Rule 13: a Planning return for decomposition restores the capability files in `targets` to their merge-base content before it is committed. The `target-docs.md` line of the bundle layout and the design-assessment sentence on the generated blueprint describe the scaffold body of §4 below. Rule 9 (rejection) is not changed here: `PROP-unmerged-proposal-rejection` owns it (`PADR-planned-direction-placement` 4). | `PADR-planned-direction-placement` |
| `CAP-DLV-delivery-roles` | `planning-worker` write row: "the proposal directory and the capability documents its `target-docs.md` `targets` list, planned rules of its own proposal only". §4.2 Scope: a proposal unit adds each capability `targets` file with source `planned-rules`. | `PADR-planned-direction-placement` 3 |

### Ad-hoc direction wording inventory

Search at this head (`rg -i` for planned, follow-up, future, not yet, not implemented, direction only, deferred and
partial over `docs/capabilities/`, read in context). No hit sits on a numbered bold-named rule, and none names an
accepted proposal or an open spec, so none becomes a marker (`PADR-planned-direction-placement` 8):

| Location | Current text | Change |
| --- | --- | --- |
| `CAP-COLL-shared-artifacts` §Public extensions, last sentence | "No concrete remote backend is shipped; the retained follow-up is `FB-remote-shared-adapter-follow-up`." | Keep "No concrete remote backend is shipped."; drop the follow-up clause (the feedback is `dismissed`). |
| `CAP-COLL-work-scope-registry` §4.9 Explicit Host observation | "A cloud-backed registry repository for initial snapshot sharing is a future direction under ADR-host-owned-scope-observation, not a deployed backend or distributed watcher." | "No cloud-backed registry repository or distributed watcher shares snapshots." |
| `CAP-HARN-agent-guidance` §Host scope observation | "Future cloud snapshot sharing is a direction only." | Delete. |
| `CAP-HARN-agent-guidance` lines 201-202 | "`docs/` is the current-state Living Spec" | "`docs/` is the Living Spec: current behavior and accepted direction on planned rules". |
| `CAP-DIST-in-repo-bundles` §7 Open Items | Two unaccepted ideas ("Not implemented.", "Not planned until a concrete need appears.") | Delete the section; renumber §8. |

Other hits are current behavior that uses the words in another sense (`planned` spec and milestone statuses,
planned writes, `future` scope horizon, `HISTORY_DEFERRED`, follow-up reporting duties) and stay.

## 2. Use cases

`UC-keep-the-living-spec-consistent` postcondition: the Living Spec "stays a trustworthy current-state contract"
becomes "stays a trustworthy contract of current behavior and of accepted direction marked on its rules". No step
changes. No other use case or Screens draft changes.

## 3. Architecture, decisions, design, domain and operations

- Decisions: `PADR-rule-markers` and `PADR-planned-direction-placement` become ADRs at handoff.
- Architecture: no new feature edge. The extension sits in `devkit_spec.features.governance`, which already depends
  on `devkit_docs.features.documents`; the marker parser sits in `devkit_docs.features.documents`; worker inspect in
  `devkit_spec.features.worker` reads `target-docs.md` from Git as it reads `tasks.md`.
- Capabilities unaffected: `CAP-DLV-proposal-handoff` (handoff step 6 rewrites a marker reference like any other
  reference into the proposal), `CAP-DLV-proposal-authoring` (its `--with-target-docs` row states no scaffold body
  text) and `CAP-DLV-proposal-acceptance` (acceptance checks are unchanged).
- Design: `DESIGN-proposal-handoff` is unaffected; handoff copies `target-docs.md` and rewrites marker references
  through the existing ID rewrite.
- Domain: none; the delivery and distribution domain documents do not define capability rules.
- Operations: none; no operations document routes rule hygiene, and the extension never fails a run.

## 4. Tooling and scaffolding

- `devkit_docs.features.documents`: marker parsing on rule item lines; rule record `marker`, `work`; reference field
  `marker`; memo format version raised with these fields.
- `devkit_docs.features.governance` (`RULE-document-reference`): report no marker reference; keep the alias and
  handed-off fix for them.
- `devkit_spec.features.governance.usecases.hygiene`: `planned_rules(workspace_root)`; entry point
  `spec-planned-rules` in `packages/devkit-spec/pyproject.toml`; the three codes as `NOTICE` advisories in
  `devkit_spec.base.errors`.
- `devkit_spec.features.worker.usecases.inputs.derive_scope`: proposal units add each `targets` file whose
  `unnamespaced(path)` (`devkit_docs.base.layout`, already imported) starts with `docs/capabilities/`; no new edge.
- `devkit_spec.features.proposals.usecases.scaffold._target_docs`: the §1 placeholder becomes
  `<Capability changes rules cannot carry: removed rules, new, renamed or retired documents, scope, interface and code
  tables. Write added and replacing rules as planned rules in the owner documents and list those files in targets.>`;
  the intro sentence drops "how the docs/ backbone will evolve" for "the Living Spec changes that capability bodies do
  not carry as planned rules".

## 5. Guidance wording

Bundle text uses placeholders only (`agent-asset-writing` Self-Containment).

1. Docs bundle constitution (`AGENTS.md`), line "`docs/` describes current behavior, …" becomes:
   "- `docs/` describes current behavior, structure and choices; keep it aligned with the implementation being
   retained. Only a capability rule marked `[planned: <work ID>]` states behavior not yet built (`capability-writing`)."
2. `living-spec-writing`, "Current State and History", new first bullet:
   "- Describe current behavior. Write behavior that is not built yet only as a planned capability rule
   (`capability-writing`); never as future-tense prose, \"not implemented\" notes or open-item lists."
3. `capability-writing`: lead sentence "the current contract of one feature area" becomes "the contract of one
   feature area: what the system guarantees now, and on rules marked planned, what it will guarantee". New section
   after Business Rules:

   ```markdown
   ## Planned and Partial Rules

   - Mark a rule that is not built yet with `[planned: <work ID>]` after its bold name and colon:
     `3. **Name**: [planned: PROP-<slug>] WHEN ...`. The work ID names the proposal or spec that delivers it. Never
     put a colon after the bracket: `[...]:` reads as a link label, not a marker.
   - In a planned rule, cite only documents that exist; leave citations of documents still to be written to the
     work's own records.
   - Write a changed rule as a planned rule under a new name whose first sentence is `Replaces **<current name>**.`;
     keep the current rule until the change lands.
   - Mark a rule that holds only in part as a lasting state with `[partial]` and state the limit in one sentence.
     Write remaining work as a separate planned rule.
   - When the work lands, remove the marker, delete the rule it replaces, drop the `Replaces` sentence and give the
     replacement the replaced rule's name unless the change intends a new one, so the rule ID stays.
   - The marker is outside the bold name, so the rule ID does not change.
   ```

4. Capability template, Business Rules comment (line 20): append "Mark a rule not built yet `**Name**: [planned:
   <work ID>]` and one that holds in part `**Name**: [partial]`."
5. Spec constitution §2 (`AGENTS.md.jinja`), first bullet's first sentence becomes "`docs/` is the Living Spec: the
   current capabilities, use cases, architecture and decisions, and the accepted direction on capability rules marked
   `[planned: <PROP or SPEC ID>]`." New bullet after it:
   "- A planned rule on the base names an accepted proposal or an open spec. Design new work compatible with it;
   implement it only when the current task is the proposal or spec it names. A `[partial]` rule is current behavior
   within its stated limit."
6. `planning.md` step 3, new sub-bullet: "Write each rule the proposal adds or changes as a planned rule
   (`capability-writing`) in its owner capability document with `[planned: PROP-<slug>]`, and list that file in
   `target-docs.md` `targets`; keep removals, new documents and non-rule changes in `target-docs.md`. Cite only
   documents that exist on the branch in a planned rule."
7. `planning-worker.md.jinja` Write boundaries, Allowed: "the proposal directory, the planned rules of this proposal
   in the capability documents its `target-docs.md` `targets` list, and a new draft proposal for a follow-up"; the
   opening sentence "The next worker reads only the proposal bundle, its envelopes and the caller's handoff" adds
   "and the planned rules in the capability files its `targets` list".
8. `payload.md` `planning-worker` row: write scope "the proposal directory and the capability files of its `targets`".
9. `proposals-catalog.md` `target-docs.md` bullet: "what the Living Spec changes beyond the planned rules written in
   capability documents: removed rules, new or retired documents, non-rule sections, use cases, Screens,
   architecture, decisions, conventions and before/after comparisons; required when the proposal writes planned
   rules, whose files its `targets` list."
10. `spec-sync` step 1, new sub-bullet: "Planned rules: list them with `devkit docs refs SPEC-<slug> --direction in`.
    Remove the marker of each delivered rule, delete each rule a delivered replacement names, drop its `Replaces`
    sentence and give the replacement the replaced rule's name unless the change intends a new one. Re-point an undelivered rule to an open proposal or spec, or remove it and hand it off as deferred work."
11. `planning.md` step 1, decomposition-return sub-bullet, appended: "Before that commit, restore each capability
    file in `target-docs.md` `targets` to its content at the branch's merge base, so the return lands no planned
    rule."
12. `backlog.md.jinja` "Return from Planning for decomposition" step 2, appended: "Before merging, confirm the return
    changes no capability document."
13. `depth-and-close.md` Supersede and Abandon rows, Steps, appended: "and delete its planned rules (`devkit docs refs
    PROP-<slug> --direction in`) in the same commit".
