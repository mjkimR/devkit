---
id: PROP-opt-in-contract-evidence-target
title: Opt-in contract evidence target blueprint
summary: "Plans the Living Spec changes that rename rule statuses to linked and unlinked, add a per-area status summary, make contract marker validation warn unless strict, retire the review marker, and remove mandatory contract-link obligations."
status: draft
proposal: PROP-opt-in-contract-evidence
created_at: 2026-12-07
targets:
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
---

# [PROP-opt-in-contract-evidence-target] Opt-in contract evidence target blueprint

This is the future contract for `PROP-opt-in-contract-evidence`. The planned rules are written in
`CAP-DOCS-contract-evidence`: section 3.1 rules 7-10, section 3.2 rule 4, section 3.3 rules 8-9 and section 3.4 rules
8-9. They cite one another by bold name, so the renumbering below changes no reference inside them. Every other change below is a removal or a non-rule change; the decisions are `PADR-opt-in-contract-links` and
`PADR-warning-contract-validation`.

## Before and after

| Need | Before | After |
| --- | --- | --- |
| A rule with a counted test | `implemented` | `linked` (only a link is proven) |
| A rule without a counted test | `unverified`, or `review` with a `[review]` marker | `unlinked`, no marker |
| Status overview per area | One `--area` call per area | `[EVIDENCE_AREA: ...]` lines and `summary.areas` in every report |
| An invalid or stale `contract` marker | Collection error; the module's tests and `devkit docs evidence` stop | A pytest warning, the link dropped, `EVIDENCE_MARKER_INVALID` in the report; `--contract-strict` restores the error |
| A delivered rule at reconcile | Test, `[review]` or a `reconcile.md` statement; P2 otherwise | Nothing required |
| An added marker in code review | Assertions audited against the rule text | Reviewed as any other test change |
| A rule without a test in drift reconciliation | Coverage gap unless `[review]` | Neither a mismatch nor a coverage gap |

## `CAP-DOCS-contract-evidence`

When the planned rules land:

- Section 3.1: delete **Validation at collection** and give **Validation with warnings** its name and position (rule
  4, rule ID `validation-at-collection` stays); every "**Validation with warnings**" in **Escalated warning**,
  **Project lookup warning**, **Strict validation** and **Invalid arguments in the index** then reads "**Validation at
  collection**". **Escalated warning**, **Project lookup warning** and **Strict validation** become rules 7-9 under
  their names. **Activation** names the registered `--contract-strict` option and `contract_strict` ini option beside
  `--contract-index`. **Opt-out** says every `ContractMarkerWarning` and every collection error of strict validation
  names the opt-out. References elsewhere to "3.1 rule 4" (3.7 rule 4, the 4.7 `CONTRACT_MARKER_INVALID` row) stay
  valid.
- Section 3.2: keep **Invalid arguments in the index** as rule 4.
- Section 3.3: keep **Area summary** and **Invalid marker notice** as rules 8 and 9.
- Section 3.4: delete **Computed status** and rename **Link-presence status** to it (`computed-status` stays); delete
  **Status selection** and rename **Status selection by link** to it (`status-selection` stays). Remove **Tested review
  marker**, **Review in reports** and **Marker review**: the `review` status, `RULE_REVIEW_TESTED` and the
  marker-assertion audit retire (`PADR-opt-in-contract-links` clauses 5 and 6). **Status is data** and **No stored
  status** stay. Section 3.4 then reads 1 **Computed status**, 2 **Status selection**, 3 **Status is data**, 4 **No
  stored status**; the 4.7 `ARGUMENT_INVALID` row's "(3.4 rule 4)" becomes "(3.4 rule 2)".
- Section 3.5 **Lookup without collection**: its last clause reads "`linked` and `unlinked` are never shown without a
  collection of every source".
- Frontmatter `summary`, section 1 and section 2 In-Scope: drop the `review` value and `RULE_REVIEW_TESTED`; name
  warning validation with the strict option, the `invalid` index list, `EVIDENCE_MARKER_INVALID` and the area summary.
  Section 1 no longer says the plugin fails collection or that the evidence is exactly what collection validated.
- Section 4.1 table: add `--contract-strict` (any run) and the ini option `contract_strict = true`; the text after the
  table gives the warning form `<CODE> <node ID> argument=<argument>: <message>` with its `fix:` line and the opt-out
  sentence, and says the collection-error form applies under strict validation or when the project's warning filters escalate
  the warning (**Escalated warning**).
- Section 4.3: `[RULE_EVIDENCE: ...]` reads `marker=planned|partial|-`; a new line
  `[EVIDENCE_AREA: <area|-> rules=<n> linked=<n> unlinked=<n> planned=<n> partial=<n>]` precedes the summary;
  `[EVIDENCE_SUMMARY: rules=<n> covered=<n> uncovered=<n> linked=<n> unlinked=<n> planned=<n> partial=<n>
  collected=<n> head=<commit>]`; "the four status counts add up to `rules`".
- Section 4.4: `[RULE_STATUS: ...]` reads `marker=planned|partial|-`.
- Section 4.5: `statuses` holds `"linked"`, `"unlinked"`, `"planned"` and `"partial"`; `summary` gains `"areas": [{"area",
  "rules", "statuses"}]` sorted by area, an empty area first as `""`. The `--contract-index` object gains `"invalid": [{"node", "argument", "code", "message"}]`;
  `version` stays `1`. An evidence source's index may omit `invalid`, and devkit reads none from a source until
  `PROP-external-evidence-source-scoping` decides otherwise.
- Section 4.6: drop `RULE_REVIEW_TESTED`; `EVIDENCE_MARKER_INVALID` is a warning (exit `0`, `1` under `--strict`); a
  pytest run with an invalid marker exits by its test results, non-zero only under strict validation or when the
  project's warning filters escalate the warning (**Escalated warning**).
- Section 4.7: the `CONTRACT_MARKER_INVALID` row says the code is a `ContractMarkerWarning` by default and a
  collection error under strict validation or when the project's warning filters escalate it (**Escalated warning**);
  add `EVIDENCE_MARKER_INVALID` (`WARNING`,
  `devkit_docs.features.evidence.models.errors.EvidenceMarkerInvalidWarning`, `evidence`: an `invalid` index item,
  section 3.3 rule 9, `[TARGET]` the node ID); delete the `RULE_REVIEW_TESTED` row; the `ARGUMENT_INVALID` row names
  the retired `--status` values.
- Section 5: rule Third loses its `[review]` marker and shows `status=unlinked marker=-`; the outputs show one
  `[EVIDENCE_AREA: ...]` line and the four status counts.

## `CAP-DOCS-document-model` (removal)

- Section 3.6 **Rule markers**: two keywords, `planned` and `partial`; drop the `[review]` meaning, its criterion
  sentence and the `ADR-review-rule-status` citation. **Marker lookalikes**: "an argument on `partial`". **Marker
  record**: `marker` is `planned`, `partial` or null. A bracket opening with `review` at the marker position is then
  ordinary rule text under the existing rules, so no rule is added.
- Frontmatter `summary` and section 2 In-Scope name the `planned` and `partial` markers only.
- `PROP-decouple-planned-rule-markers` rewrites the same three rules for bare `[planned]`; whichever Development lands
  second edits the text the first left.

## `CAP-GOV-spec-rules` (removal)

- Section 3.18: the lead names planned and partial markers; delete the `SPEC_REVIEW_MALFORMED` bullet of **Planned rule
  notices** (the code has no other row in the document). `PROP-decouple-planned-rule-markers` replaces the two
  `SPEC_PLANNED_*` bullets of the same rule.

## `CAP-DLV-delivery-workflows` (removal)

- Rule 15 **`activity-effort` sets the review, never the floor**: delete the two sentences from "At every effort the
  implementer's `spec-sync` MUST run `devkit docs evidence`" through "it never blocks reconcile and reads no test
  results." No sentence replaces them (`PADR-opt-in-contract-links` clause 6). `PROP-decouple-planned-rule-markers`
  adds its target-document `[planned]` inspection to `spec-sync` and `reconcile-reviewer` separately.

## `CAP-DLV-drift-reconciliation` (non-rule items of section 3)

- Item 2: keep the rule-by-rule review and rule-ID citation; collected `contract` tests from `devkit docs evidence`
  are supporting evidence for a rule, not a requirement.
- Item 3: replace "and so MUST a capability rule with no collected `contract` test unless it is marked `[review]`
  (...)" with: a capability rule without a counted `contract` test is neither a mismatch nor a coverage gap.

## `CAP-HARN-agent-guidance` (non-rule table)

- The skill table's `spec-sync` row drops `docs evidence` from its commands: `spec-sync` no longer runs the evidence
  check.

## `[review]` strip (capabilities)

Development removes the 137 `[review]` markers at its own head, re-derived first with
`devkit docs evidence --status review -n 0 --format json` before the status code changes (137 at the Planning head,
in 16 files led by `CAP-DLV-performance-pass`, `CAP-DLV-deep-research` and `CAP-DLV-adaptive-development`). Each rule
line `N. **Name**: [review] <text>` becomes `N. **Name**: <text>`; nothing else in the rule changes. Verified by: no
rule line of `docs/capabilities/` opens its text with `[review]`, and `devkit docs evidence --format json -n 0` reports
`unlinked` equal to the stripped count plus the rules unlinked before.

## Decisions

- Handoff promotes `PADR-opt-in-contract-links` and `PADR-warning-contract-validation`.
- Development sets `ADR-review-rule-status` to `status: superseded` with `superseded_by`, and adds the reciprocal
  "Superseded in part by" lines `RULE-decision-supersession` requires to `ADR-computed-rule-status`, `ADR-rule-show`,
  `ADR-contract-marker-plugin`, `ADR-collected-rule-evidence` and `ADR-capability-rule-ids`. No ADR is deleted.

## Steering, architecture and package documents (no rule IDs)

- `docs/steering/glossary.md`: **Contract marker** — an optional link from a test to the rules it checks, warned about
  at collection when invalid (an error only under strict validation); **Rule status** — `linked`, `unlinked`,
  `planned`, `partial`, with `linked` proving only a link.
- `docs/architecture/ARCH-05-2-components.md`: the `devkit_docs.features.evidence` row says "contract marker
  validation (warning by default)"; the `pytest11` sentence is unchanged.
- `packages/devkit-docs/README.md`: the status list (`linked`, `unlinked`, `planned`, `partial`), the plugin section
  (warning by default, `--contract-strict`, the opt-out for a project-owned marker) and the `services/status.py`
  module line without `RULE_REVIEW_TESTED`.
- `guides/INSTALL_GUIDE.md` upgrade bullet: an invalid marker now warns; `--contract-strict` restores the collection
  error; a project-owned `contract` marker still needs `-p no:devkit-contract`; under `filterwarnings = error` an
  invalid marker fails its module's collection; managed rule tests that `devkit rules test` runs carry devkit's own
  rule IDs, so in a consumer project they warn as unresolved and need no action.

## Bundle assets (no rule IDs)

Development runs `uv run devkit get-context authoring` before editing these.

- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md`: the section becomes
  "Planned and Partial Rules"; delete the `[review]` and `RULE_REVIEW_TESTED` bullets; one line says a test MAY name
  the rule it checks with `@pytest.mark.contract`, worth adding for a high-value invariant, and that no rule needs one.
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/capability.md`: the rule-name comment drops
  `[review]`.
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md`: delete the
  `devkit docs evidence --uncovered` step and its three outcomes.
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md`: delete the two P2 items
  (uncovered delivered rule; observable `[review]` rule).
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/SKILL.md`: delete the marker-assertion
  audit sentence.
- `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md`: as
  `CAP-DLV-drift-reconciliation` item 3 above; drop the `[review]` reading.
- Guidance tests asserting the removed text, among them
  `packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py`.

## Tests citing changed rule IDs

- `contract` markers naming the removed rules `CAP-DOCS-contract-evidence#tested-review-marker` and
  `CAP-DOCS-contract-evidence#review-in-reports` go with the tests that verify the retired behavior
  (`packages/devkit-docs/tests/integration/features/evidence/test_review_status.py` and the review cases elsewhere);
  a kept test moves to the rule it checks. Markers naming `validation-at-collection`, `computed-status` and
  `status-selection` keep their IDs; their tests change to the new behavior. New planned rules get tests as
  `PADR-warning-contract-validation` and `PADR-opt-in-contract-links` Confirmation list, links optional.

## Source (no rule IDs)

- `packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py`: options, warnings, strict mode, `invalid` in the
  index.
- `packages/devkit-docs/src/devkit_docs/features/evidence/`: `services/status.py`, `usecases/validate.py`,
  `usecases/collect.py`, `usecases/index.py`, `usecases/report.py`, `usecases/show.py`, `cli/commands.py`,
  `cli/show.py`, `models/errors.py` (`EvidenceMarkerInvalidWarning`; `RuleReviewTestedNotice` removed).
- `packages/devkit-docs/src/devkit_docs/features/documents/`: `models/rules.py`, `models/model.py`, `__init__.py`
  (`REVIEW` removed).
- `packages/devkit-spec/src/devkit_spec/base/errors.py` and
  `packages/devkit-spec/src/devkit_spec/features/governance/usecases/hygiene.py`: `ReviewMalformedNotice` and the
  `REVIEW` branch removed with the `devkit-docs` keyword, in one task.
- No `pyproject.toml` changes. Only if the user's answer opts this repository into strict validation:
  `.github/workflows/ci.yml` (the `just test` step sets `PYTEST_ADDOPTS=--contract-strict`) and the Test Suite row of
  `docs/development/ci-cd.md`, both then added to `boundaries.owns`.

## Design, domain and operations

- Design: the three `DESIGN` documents (`DESIGN-distribution-file-directory-replacement`, `DESIGN-proposal-handoff`,
  `DESIGN-workflow-stage-evaluation`) say nothing about contract markers or rule status; the index format stays in
  its owner, `CAP-DOCS-contract-evidence` section 4.5. Unaffected.
- Domain: the four `DOMAIN` documents hold no statement on rule status or contract links; the glossary entries above
  are the only domain statements. Unaffected.
- Operations: no `OPS` document covers test collection or contract evidence. Unaffected.
