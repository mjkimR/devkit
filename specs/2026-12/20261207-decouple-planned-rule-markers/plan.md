---
id: PLAN-decouple-planned-rule-markers
spec: SPEC-decouple-planned-rule-markers
---

# Technical Plan: `SPEC-decouple-planned-rule-markers` Decouple planned rule markers from work IDs and simplify proposal conflict handling

## 1. Constitution & Invariant Review

- The two decisions are accepted ADRs: `ADR-bare-planned-markers` (grammar, records, lookups, hygiene, migration)
  and `ADR-blueprint-held-direction` (Planning drafts, worker scope, session Doc-first lane, scoped implementation,
  `spec-sync` settlement). Their partial-supersession pointers on `ADR-rule-markers`, `ADR-computed-rule-status`,
  `ADR-rule-show`, `ADR-planned-direction-placement` and `ADR-discard-rejected-planning` were written at handoff.
  No further ADR is needed.
- `ARCH-08-1-agent-output`: new codes are `NOTICE` advisories with stable codes and `[TARGET]`/`[FIX]`; none
  changes an exit, `--strict` included (section 6).
- Architecture: no feature edge changes. devkit-docs stays workflow-neutral (it reads no work document once `work`
  and `work_status` go); devkit-spec's hygiene keeps importing the public `devkit_docs.features.documents` API only.
  `.devkit/architecture.toml`, `RULE-cli-contract` and `devkit_agt` are unchanged.
- The `spec-sync` evidence check that planned rule 20's last sentence extends was retired by
  `SPEC-opt-in-contract-evidence` (rule 15 of `CAP-DLV-delivery-workflows` has none), so that sentence is dropped
  when rule 20 lands (spec assumption 1).

## 2. Architecture Overview & Impact

- Target Docs Blueprint: `PROP-decouple-planned-rule-markers-target` (Living Spec targets for this plan and
  `reconcile.md`).
- `devkit_docs.features.documents`: `models/rules.py` reads a bare `[planned]` as valid and any argument as
  malformed, with no work capture and no marker span; `models/model.py` drops `Rule.work` and `Reference.marker`;
  `models/parse.py` records no marker reference; `repositories/memo.py` moves to `FORMAT_VERSION = 4` with the
  shortened rule and reference field lists. `Reference.to_dict` drops `marker`, so `devkit docs refs --format json`
  loses `references[].marker`.
- `devkit_docs.features.governance.usecases.document_reference`: the `ref.marker` exemption goes (no marker
  reference exists).
- `devkit_docs.features.evidence`: `usecases/report.py` and `usecases/show.py` drop `work` and `work_status`
  (`_work_status` removed); both return `RULE_PLANNED_LINKED`
  (`devkit_docs.features.evidence.models.errors.RulePlannedLinkedNotice`, `NOTICE`) for a `planned`-marked rule
  with a counted test, computed over the selection after filtering and before paging; `cli/` text lines drop
  `work=` and `work_status=`.
- `devkit_spec.features.governance.usecases.hygiene.planned_rules`: returns `SPEC_PLANNED_MALFORMED`,
  `SPEC_PARTIAL_MALFORMED`, `SPEC_PLANNED_DOCUMENT_LIVE` and one `SPEC_PLANNED_INVENTORY`; `devkit_spec.base.errors`
  retires `PlannedWithoutWorkNotice` and `PlannedWorkEndedNotice` and adds `PlannedMalformedNotice`,
  `PlannedDocumentLiveNotice` and `PlannedInventoryNotice`. The entry point name `spec-planned-rules` is unchanged.
- `devkit_spec.features.worker.usecases.inputs`: the `planned-rules` branch goes; a Planning unit's scope is its
  proposal directory (`parse_targets` stays for reconcile).
- `devkit_spec.features.proposals.usecases.scaffold`: the scaffolded `target-docs.md` asks for rule drafts.
- Handoff code is unchanged: with no marker reference, the generic ID rewrite no longer touches markers.
- Guidance: docs bundle (`AGENTS.md`, `capability-writing`, `living-spec-writing`, capability template,
  `RULE-document-reference` guide), spec bundle (constitution, `planning`, `planning-worker`, `spec-sync`,
  `reconcile-reviewer`, `sdd-session-feature`, close/Backlog/catalog references, decomposer, payload, plan/specify/
  review skills where they name the marker form), catalog `drift-reconciliation` playbook; `devkit sync` outputs.
- Living Spec: the planned rules land in `CAP-DOCS-document-model`, `CAP-DOCS-contract-evidence`,
  `CAP-GOV-spec-rules`, `CAP-DLV-delivery-workflows` and `CAP-DLV-proposal-planning`; non-rule edits in those plus
  `CAP-DOCS-document-lookup`, `CAP-DLV-delivery-roles`, `CAP-DLV-drift-reconciliation`,
  `UC-plan-and-hand-off-a-proposal`, `ARCH-04-1-ecosystem-boundaries` and the glossary.

### Planned Boundaries:
- `docs/capabilities/documents/CAP-DOCS-document-model.md`
- `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`
- `docs/capabilities/documents/CAP-DOCS-document-lookup.md`
- `docs/capabilities/governance/CAP-GOV-spec-rules.md`
- `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`
- `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`
- `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`
- `docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md`
- `docs/decisions/`
- `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`
- `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`
- `docs/steering/glossary.md`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/src/devkit_docs/features/evidence/`
- `packages/devkit-docs/src/devkit_docs/features/governance/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/`
- `packages/devkit-docs/tests/`
- `packages/devkit-spec/src/devkit_spec/base/`
- `packages/devkit-spec/src/devkit_spec/features/proposals/`
- `packages/devkit-spec/src/devkit_spec/features/governance/`
- `packages/devkit-spec/src/devkit_spec/features/worker/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/`
- `packages/devkit-spec/tests/`
- `packages/devkit-catalog/src/devkit_catalog/maintenance/`
- `packages/devkit-catalog/tests/`

### Excluded Boundaries:
- `specs/` (other bundles)

## 3. Component & Interface Design

```python
# devkit_docs.features.documents.models.model
@dataclass(frozen=True, slots=True)
class Rule:
    slug: str; name: str; line: int; end_line: int
    marker: str | None = None      # "planned" | "partial" | None
    malformed: bool = False        # no work field

# Reference: no marker field; to_dict() has no "marker" key.

# devkit_docs.features.documents.models.rules
def rules_with_markers(text, *, start=0, first_line=1) -> tuple[Rule, ...]  # renamed result: rules only
# repositories/memo.py: FORMAT_VERSION = 4
#   Rule fields: ("slug", "name", "line", "end_line", "marker", "malformed")
#   Reference fields: (..., "rule", "rule_end")  # no "marker"
```

Output contracts (`CAP-DOCS-contract-evidence` section 4):

```text
[RULE_EVIDENCE: <rule ID> counted=<n> excluded=<n> conditional=<n> status=<status|-> marker=planned|partial|-]
[RULE_STATUS: <rule ID> status=<status|-> marker=planned|partial|- counted=<n|-> ... name="<name>"]
```

`RULE_PLANNED_LINKED` (`NOTICE`): message `<rule ID> is planned but has <n> counted test(s)`, `[TARGET]`
`<path>:<line>`, `[FIX]` "Remove the [planned] marker when the behavior is built; otherwise remove the test's
contract link to the rule".

Hygiene codes (`NOTICE`, `devkit_spec.base.errors`): `SPEC_PLANNED_MALFORMED` (`[TARGET]` `<path>:<line>`, fixed
`[FIX]` naming the bare form and the open-work exception), `SPEC_PARTIAL_MALFORMED` (unchanged),
`SPEC_PLANNED_DOCUMENT_LIVE` (`[TARGET]` the document path), `SPEC_PLANNED_INVENTORY` (message
`planned inventory: <n> planned rules, <n> partial rules, <n> planned documents`, `[TARGET]` the sorted capability
IDs holding planned rules, none when there is none).

The new persisted format (memo format 4) is owned by `CAP-DOCS-document-model` section 3.4; the new codes by
`CAP-DOCS-contract-evidence` section 4.7 and `CAP-GOV-spec-rules` section 3.18.

## 4. Storage & State Management

The parse memo changes format version from `3` to `4`; an older memo is discarded silently and rebuilt by the next
walking load (existing memo-silence rule). Nothing else is persisted.

## 5. Error Handling & Edge Cases

- A legacy `[planned: <ID>]` reads as planned and malformed; its ID yields no reference, so a dangling or handed-off
  ID never surfaces in `RULE-document-reference` and handoff leaves it as written.
- `RULE_PLANNED_LINKED` is computed only when a collection is available (a rule without collection has no counted
  tests); an uncollected rule (3.7 rule 9) never raises it.
- `SPEC_PLANNED_DOCUMENT_LIVE` needs a non-empty `entrypoints` list whose every entry exists; it skips historical
  and terminal documents.
- A project without the spec bundle gets none of the hygiene notices (unchanged).

## 6. Verification & Test Plan

- Unit and integration tests per task (below); `uv run ruff check`, `uv run ruff format --check`, the type checker
  (`just typecheck` or the repository's `just lint`), `just test-affected` with its `mode=full` fallback.
- `uv run devkit rules check --ci` on the unit and touched docs; `uv run devkit sync --check` after bundle edits.
- Migration check: `rg '\[planned: ' docs/capabilities` lists only `PROP-living-spec-guidance-cleanup` markers.
- Formal responsibility: design `DESIGN-proposal-handoff` unaffected (its "planned" names planned file paths; the
  handoff steps do not change); domain `DOMAIN-delivery-relationships` and `DOMAIN-feedback-lifecycle` unaffected
  (neither names markers or the Planning write scope); operations: no OPS document covers markers, hygiene or
  Planning. Confirmed against the diff in `reconcile.md`.
