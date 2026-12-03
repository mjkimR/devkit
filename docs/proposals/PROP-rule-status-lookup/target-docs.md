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
  - file: docs/steering/glossary.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: packages/devkit-docs/README.md
  - file: packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md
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
| Where it is built | The capability's `entrypoints` (document-level) | File paths cited in the rule, else the document's `entrypoints` |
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
  `marker` and `work`, and the summary counts the whole selection per status.
- New section 3.5 "`devkit docs show <CAP ID>#<slug>...`" with the rules of `PADR-rule-show` decisions 1-7 and 10:
  **Rule arguments only**, **One collection per call**, **Decisions cited in the rule**, **Rule entrypoints**,
  **Rule text as written**, **Lookup is data**.
- Section 4: the `show` signature in 4.2; `[RULE_EVIDENCE: ...]` gains `status=<status>` after `conditional=`, and
  `[EVIDENCE_SUMMARY: ...]` gains `implemented=<n> unverified=<n> planned=<n> partial=<n>` after `uncovered=`; a new
  4.x for `show` text (`PADR-rule-show` decision 8: `RULE_STATUS`, `RULE_DECISION`, `RULE_ENTRYPOINT`,
  `EVIDENCE_TEST`, `RULE_TEXT`, `RULE_SHOW`); JSON: evidence rule items gain `status`, `marker`, `work`, its summary
  gains `statuses: {"implemented", "unverified", "planned", "partial"}`; the `show` object of decision 9. Exit codes
  and the error table name `show` beside `evidence` for every collection and resolution code and for
  `ARGUMENT_INVALID` (a non-rule argument).
- Section 5: extend the example with the `status` key and one `devkit docs show` output.

## `CAP-DOCS-document-lookup`

- Section 2 Out-of-Scope: next to "Per-rule test evidence (`devkit docs evidence`)", add "Computed rule status and
  the rule lookup (`devkit docs show`)", owned by `CAP-DOCS-contract-evidence`. Rule 3 ("A rule has no `status` of its
  own here") stays.

## Glossary

New row **Rule status**: the computed state of a capability rule (`implemented`, `unverified`, `planned`,
`partial`) derived on each call from its in-text marker and its collected contract marker tests; excludes the
capability's lifecycle `status` and test results. Owner `CAP-DOCS-contract-evidence`; avoid "rule state", "coverage";
code identifiers `status` in `devkit docs evidence` and `devkit docs show`.

## `ARCH-05-2-components`

The devkit-docs node label "documents, document rules, contract evidence" becomes "documents, document rules,
contract evidence and rule status"; no new edge or component.

## `packages/devkit-docs/README.md`

List `devkit docs show` beside `devkit docs evidence` in the command overview.

## `capability-writing`

After "End a rule a check enforces with that check: `RULE-<slug>` or a test path", add one sentence: a
workspace-relative file path in a code span inside a rule is listed as that rule's entrypoint by `devkit docs show`;
cite files, never directories. (Only when the user's answer to q1 keeps option (a); option (b) replaces this with the
explicit line's form; option (c) drops this item.)

## Unaffected

- `docs/domain/`, `docs/designs/`, `docs/operations/`: no document covers documents or evidence (`rg evidence`
  over them matches only unrelated delivery and distribution text).
- `CAP-DOCS-document-model`: the rule record gains `marker` and `work` through `PROP-planned-rule-markers`, not here.
- `CAP-GOV-spec-rules`: no new `RULE-*` check (`PADR-rule-show` decision 11).
- `.devkit/architecture.toml`: no new `feature_dependencies` edge (`PADR-computed-rule-status` decision 2).
