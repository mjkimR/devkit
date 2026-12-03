---
id: PROP-rule-status-lookup-target
title: Rule status lookup target blueprint
summary: "Plans the Living Spec and guidance changes that add computed rule status to devkit docs evidence and the rule lookup devkit docs show."
status: draft
proposal: PROP-rule-status-lookup
created_at: 2026-12-03
targets:
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
  - file: docs/steering/glossary.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: packages/devkit-docs/README.md
  - file: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md
  - file: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md
---

# [PROP-rule-status-lookup-target] Rule status lookup target blueprint

This is the future contract for `PROP-rule-status-lookup`; the owner documents stay unchanged during this Planning.
Decisions: `PADR-computed-rule-status` (status values, owner, no cache, the per-area report) and `PADR-rule-show`
(the lookup command and its output). The rule record fields `marker` and `work` come from `PADR-rule-markers` of
`PROP-planned-rule-markers`, whose Development integrates first.

## Before and after

| Need | Before | After |
| --- | --- | --- |
| Status of one rule | Read the title for a marker, run `devkit docs evidence <rule ID>`, judge | `devkit docs show <CAP ID>#<slug>` prints `status=` |
| Why a rule exists | `devkit docs refs <CAP ID>#<slug> --direction out`, then resolve each decision | `[RULE_DECISION: ...]` lines with status |
| Where it is built | The capability's `entrypoints` (document-level) | The rule's opt-in `Entrypoints:` line, then the document's `entrypoints` |
| Status of an area | Not available | `devkit docs evidence --area <text> --limit 0 --format json` with `status` per rule and per-status counts |

## `CAP-DOCS-contract-evidence`

- Title becomes "Contract Markers, Rule Evidence and Rule Status"; the summary adds computed rule status and
  `devkit docs show`; `entrypoints` unchanged (the `evidence` feature directory already covers the new code).
- Section 2: remove the Out-of-Scope item "Computed rule status and a rule lookup that combines it with evidence";
  add both to In-Scope. Keep "Test results, stored reports, per-rule verification commits and a cache of the index".
- New section 3.4 "Rule status" (the current 3.4 becomes 3.6), rules from `PADR-computed-rule-status` decision 1:
  **Computed status** (the four values, their precedence and the counts kept beside them), **No stored status** (no
  field, file or cache; one collection per call), **Status is data** (exit `0` whatever the statuses).
- Section 3.3 `devkit docs evidence`: a new rule **Status in the report**: each reported rule carries its status,
  `marker` and `work`, and the summary counts the whole selection per status; `covered`, `uncovered` and
  `--uncovered` keep their counted-test meaning, independent of status. Rule 1 states that the report reads the
  working tree and `head` names its HEAD commit.
- New section 3.5 "`devkit docs show <CAP ID>#<slug>...`" with the rules of `PADR-rule-show` decisions 1-7, 10
  and 12: **Rule arguments only** (all argument errors reported before any collection), **One collection per call**,
  **Lookup without collection** (degraded output and `RULE_EVIDENCE_UNCOLLECTED`), **Decisions cited in the rule**
  (kinds `decision` and `proposal-decision`), **Rule entrypoints** (the opt-in `Entrypoints:` line, then the
  document's, `RULE_ENTRYPOINT_INVALID`), **Rule text as written**, **Lookup is data**.
- Section 4: the `show` signature in 4.2; `[RULE_EVIDENCE: ...]` gains `status=<status> marker=planned|partial|-
  work=<ID|->` after `conditional=`, and
  `[EVIDENCE_SUMMARY: ...]` gains `implemented=<n> unverified=<n> planned=<n> partial=<n>` after `uncovered=`; a new
  4.x for `show` text (`PADR-rule-show` decision 8: `RULE_STATUS`, `RULE_DECISION`, `RULE_ENTRYPOINT`,
  `EVIDENCE_TEST`, `RULE_SHOW`, then the `RULE_TEXT` blocks last); JSON: evidence rule items gain `status`, `marker`, `work`, its summary
  gains `statuses: {"implemented", "unverified", "planned", "partial"}`; the `show` object of decision 9. Exit codes
  and the error table name `show` beside `evidence` for every resolution code and for `ARGUMENT_INVALID` (a
  non-rule argument); the collection codes stay `evidence` errors and become, for `show`, the cause named by the new
  warning `RULE_EVIDENCE_UNCOLLECTED`; the new warning `RULE_ENTRYPOINT_INVALID` belongs to `show`.
- Section 5: extend the example with the `status` key and one `devkit docs show` output.

## `CAP-DOCS-document-lookup`

- Section 2 Out-of-Scope: next to "Per-rule test evidence (`devkit docs evidence`)", add "Computed rule status and
  the rule lookup (`devkit docs show`)", owned by `CAP-DOCS-contract-evidence`. Rule 3 ("A rule has no `status` of its
  own here") stays.

## Glossary

New row **Rule status**: the computed state of a capability rule (`implemented`, `unverified`, `planned`,
`partial`) derived on each call from its in-text marker and its collected contract marker tests; excludes the
capability's lifecycle `status`, test results and `covered`/`uncovered` (counted tests only). Owner
`CAP-DOCS-contract-evidence`; avoid "rule state"; code identifiers `status` in `devkit docs evidence` and
`devkit docs show`.

## `ARCH-05-2-components`

The devkit-docs node label "documents, document rules, contract evidence" becomes "documents, document rules,
contract evidence and rule status"; no new edge or component.

## `packages/devkit-docs/README.md`

List `devkit docs show` beside `devkit docs evidence` in the command overview.

## `CAP-TRACE-code-entrypoints`

Section 1 and the path contract: a capability rule MAY declare file-level entrypoints on an indented
`Entrypoints:` line, read under the same path contract (files only) by `devkit docs show` and reported by its
warning `RULE_ENTRYPOINT_INVALID`, never by `RULE-code-entrypoints`; `devkit docs list --file` stays document-level.
Section 2 Out-of-Scope gains that the reverse query and the rule cover frontmatter `entrypoints` only.

## `capability-writing`

After "End a rule a check enforces with that check: `RULE-<slug>` or a test path", add: a rule MAY end with one
indented line `Entrypoints:` followed by comma-separated code spans of workspace-relative files where it is built;
omit it when the capability's `entrypoints` suffice. (Only under q1 option (b); option (a) replaces it with a note
that cited file paths are listed; option (c) drops this item and the `CAP-TRACE-code-entrypoints` item.)

## Docs bundle `AGENTS.md`

Next to `devkit docs resolve` and `devkit docs refs`, one line: `devkit docs show <CAP ID>#<slug>` for a rule's
status, decisions, entrypoints and evidence.

## `.devkit/architecture.toml`

`feature_dependencies.evidence` adds `devkit_docs.features.governance` (rule-level entrypoints reuse
`devkit_docs.features.governance.services.entrypoint_paths`); dropped under q1 option (c).

## Unaffected

- `docs/domain/`, `docs/designs/`, `docs/operations/`: no document covers documents or evidence (`rg evidence`
  over them matches only unrelated delivery and distribution text).
- `CAP-DOCS-document-model`: the rule record gains `marker` and `work` through `PROP-planned-rule-markers`, not here.
- `CAP-GOV-spec-rules`: no new `RULE-*` check (`PADR-rule-show` decision 11).
