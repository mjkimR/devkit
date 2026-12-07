---
id: PROP-external-evidence-source-scoping-target
title: Scoped and degradable evidence sources target blueprint
summary: "Plans the Living Spec changes that scope evidence sources by capability, report an unavailable source as a warning with uncollected statuses, make Vitest contract tags opt-in and check present tags in CI."
status: draft
proposal: PROP-external-evidence-source-scoping
created_at: 2026-12-07
targets:
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
---

# [PROP-external-evidence-source-scoping-target] Scoped and degradable evidence sources target blueprint

This is the future contract for `PROP-external-evidence-source-scoping`. The planned rules are written:
`CAP-DOCS-contract-evidence` 3.3 rule 10, 3.5 rules 14 and 15 and 3.7 rules 7-14, and `CAP-VIEW-repository-viewer`
section 6.1 rules 5-7. The rest below is the non-rule change Development makes. Facts are pinned to the Planning head
(`MAT-external-evidence-source-scoping-planning-evidence`).

## Before and after

| Need | Before | After |
| --- | --- | --- |
| `devkit docs evidence --area documents` on a host without `node_modules` | `EVIDENCE_SOURCE_FAILED`, exit `2`, no report | Report; the `viewer` source is not run (scope `CAP-VIEW-repository-viewer`) |
| `devkit docs evidence` (everything) on that host | `EVIDENCE_SOURCE_FAILED`, exit `2` | Report with `EVIDENCE_SOURCE_UNAVAILABLE` (exit `0`, `1` under `--strict`); viewer rules with no counted pytest test show `status=-`, count under `uncollected` and leave `uncovered` |
| `devkit docs show <viewer rule>` on that host | Lookup without any tests or status (`RULE_EVIDENCE_UNCOLLECTED`) | Lookup with pytest tests; status absent only when no counted test or marker gives one |
| A source that crashes or writes a malformed index | `EVIDENCE_SOURCE_FAILED`, exit `2` | Unchanged; a path-like command that cannot start is broken too |
| A source key that is not a rule ID, does not resolve or lies outside the source's `capabilities` | `EVIDENCE_SOURCE_FAILED`, exit `2` (no out-of-scope check) | The key never counts; one `EVIDENCE_MARKER_INVALID` per key (exit `0`, `1` under `--strict`) |
| A new worktree here | `just init && just viewer install` (needs Node, runs `npm ci`) | `just init` (user decision, q2) |
| A frontend test without a tag | Breaks rule "Frontend contract tags" (MUST) | Allowed |
| A declared tag naming a renamed rule | Passes `vitest run` and CI; fails every local `devkit docs evidence` | Warns `EVIDENCE_MARKER_INVALID` locally; fails the CI `viewer` job (`--strict`) |

## `CAP-DOCS-contract-evidence`

- Frontmatter `summary`, section 1 and section 2 In-Scope: evidence sources are scoped by capability and an
  unavailable source degrades the report with a warning; section 1's last sentence ("a declared source that cannot run
  fails the report") becomes "a source that cannot run on this host is reported unavailable, an invalid key it writes
  is dropped with a warning, and a broken source fails the report", citing the promoted
  `PADR-unavailable-evidence-source`, `PADR-warning-source-keys` and `PADR-scoped-evidence-sources` ADR IDs.
- When the planned rules land: delete **Evidence report**, **Lookup without collection**, **Evidence sources**,
  **Source run**, **Source validation** and **Source failure**, give each replacement the replaced name (rule IDs
  `evidence-report`, `lookup-without-collection`, `evidence-sources`, `source-run`, `source-validation` and
  `source-failure` stay) and move it to the replaced position; the new rules **Lookup with an unavailable source**, **Source scope enforcement**,
  **Unavailable source**, **Status without a source** and **Uncollected in the summary** keep their names. Renumber
  the cross-references (`3.3 rule 10` back to `3.3 rule 1`, `3.7 rule 8` to `3.7 rule 2`, `3.7 rule 14` to `3.7 rule 4`, `3.7 rule 11` to
  `13` to their final positions).
- Restatements at landing of the exceptions rules "Status without a source" and "Uncollected in the summary" already
  state with precedence: 3.4 rule 1 (**Computed status**) ends "except a rule 3.7 rule 12 leaves without status";
  3.3 rule 6 (**Status in the report**) counts per status only the rules that have one; 3.4 rule 3 (or its
  replacement when `SPEC-opt-in-contract-evidence` lands first) reads "the status counts and `uncollected` add up to
  `rules`". These rules are not replaced here because the dependency is expected to replace some of them; the
  behavior change is carried by the planned rules 3.7 rules 12 and 13, and the landing edit only points the kept text
  at them.
- Section 4.3: `[EVIDENCE_SUMMARY: ...]` gains `uncollected=<n>` after the last status count; `[RULE_EVIDENCE: ...]`
  may carry `status=-`; `uncollected` is always printed (`0` without an unavailable source). Section 4.4: `[RULE_STATUS: ...]` `status=-` also for a rule without status under an
  unavailable source. Section 4.5: the `evidence` JSON `summary` always carries `"uncollected"`; a rule's `"status"` may be
  `null`; the repository example adds `capabilities = ["CAP-VIEW-repository-viewer"]`.
- Section 4.6: a report or lookup with an unavailable source exits `0` (`1` under `--strict`).
- Section 4.7: add `EVIDENCE_SOURCE_UNAVAILABLE` (`WARNING`,
  `devkit_docs.features.evidence.models.errors.EvidenceSourceUnavailableWarning`): `evidence` and `show`, a run source
  exited `69` or its bare command is not on `PATH`; the message names the source and its scope and carries the bounded output; `[FIX]`
  is the source's `setup` when declared. Narrow the `EVIDENCE_SOURCE_FAILED` row to the broken process and index cases
  (no key case); extend the `EVIDENCE_MARKER_INVALID` row (added by `SPEC-opt-in-contract-evidence`) to source keys,
  with the per-key code `EVIDENCE_SOURCE_OUT_OF_SCOPE` beside `CONTRACT_MARKER_INVALID` and the resolution codes;
  extend `DOCS_CONFIG_INVALID` with a malformed or unresolved
  `capabilities` value.
- Section 5: add an example of an unavailable scoped source with one `uncollected` rule.

## `CAP-VIEW-repository-viewer`

- Section 6.1 introduction: the last sentence becomes "Collecting it needs Node and the frontend dependencies
  (`just viewer install`); without them the source reports unavailable (rule 6), and its scope is this capability."
- When the planned rules land: delete **Frontend contract tags**, rename the replacement to it (rule ID
  `frontend-contract-tags` stays) and move it to position 1.
- Rule 4 (**No focused tests in evidence**) keeps its non-zero exit; Development makes sure that exit is not `69`.

## Unaffected, with reason

- `CAP-DOCS-namespaces`: section 3.1 checks only the `evidence` table's shape and leaves entry keys to
  `CAP-DOCS-contract-evidence` 3.7 rule 1; section 4 names a source example in the config template, not its keys.
  Removed from `boundaries.owns`.
- `CAP-WT-task-worktrees`: the `WORKTREE_SETUP_FAILED` behavior is unchanged; only this repository's `setup` value
  changes.
- Architecture: no new package, feature or layer; `features/evidence/` keeps its layers and `devkit-docs` imports no
  consumer (`ARCH-05-2-components`).
- Design, domain and operations: no `DESIGN-`, `DOMAIN-` or `OPS-` document describes evidence collection; at the
  Planning head none under `docs/designs/`, `docs/domain/` or `docs/operations/` mentions `contract-index`, an
  evidence source or `devkit docs evidence` (the one search hit, `DOMAIN-bundle-selection-and-installation`, means
  sync receipt evidence).

## Decisions

- Promote `PADR-scoped-evidence-sources` (supersedes in part `ADR-external-evidence-sources` decisions 1 and 2),
  `PADR-unavailable-evidence-source` (supersedes in part `ADR-evidence-source-failure` decisions 1 and 3),
  `PADR-warning-source-keys` (supersedes in part `ADR-external-evidence-sources` decision 3 and the key case of
  `ADR-evidence-source-failure` decision 1) and `PADR-opt-in-vitest-contract-tags` (supersedes in part `ADR-vitest-rule-tags` decision 1). Each earlier ADR stays
  `accepted` and gains the "Superseded in part by" line repeating the statement text (`decision-writing`).

## Repository files

- `.devkit/config.toml`: the `viewer` source gains `capabilities = ["CAP-VIEW-repository-viewer"]`; `[worktree]
  setup = "just init"` with its comment updated (q2).
- `guides/INSTALL_GUIDE.md`: the evidence source paragraph names `capabilities`, the exit `69` convention for an
  unavailable source, that an invalid source key warns and that every other failure still stops the report.
- `packages/devkit-docs/src/devkit_docs/features/documents/repositories/config.py`: the commented config template's
  source example gains a `capabilities` key with its help.
- `packages/devkit-docs/README.md`: the evidence source paragraph names `capabilities`, the unavailable case
  (`EVIDENCE_SOURCE_UNAVAILABLE`, exit `69`), an invalid key (`EVIDENCE_MARKER_INVALID`) and the broken case
  (`EVIDENCE_SOURCE_FAILED`).
- `scripts/viewer.sh`: `contract-index` checks `node` and `node_modules` and exits `69`; the other actions keep exit
  `2` for a missing install (`packages/devkit/tests/integration/package/test_viewer_script.py` gains the
  `contract-index` case).
- `.github/workflows/ci.yml`: the `viewer` job runs `just init` instead of `just init viewer` and adds the strict
  evidence step after `just viewer install`; the header comment says so. `docs/development/ci-cd.md` adds the step to
  its table. `docs/development/reference/viewer.md` names exit `69` for `contract-index` and drops the worktree-setup
  sentence (q2).

## Cross-proposal notes

- `SPEC-opt-in-contract-evidence` (dependency, in Planning) renames the test-dependent statuses (`implemented` and
  `unverified` to `linked` and `unlinked`) and retires `review`. The planned rules here never name those tokens: rule
  "Status without a source" keys on "a counted test or a `planned` or `partial` marker", which holds under either
  vocabulary. That proposal makes an invalid pytest marker argument the warning `EVIDENCE_MARKER_INVALID` and leaves
  evidence-source keys to this proposal. Decision (`PADR-warning-source-keys`): source keys degrade too. Rule "Source
  key validation" (replacing "Source validation") drops an invalid or unresolved key with one `EVIDENCE_MARKER_INVALID`
  per key and never fails `EVIDENCE_SOURCE_FAILED` for a key; rule "Source scope enforcement" reports an out-of-scope
  key the same way (code `EVIDENCE_SOURCE_OUT_OF_SCOPE`), and the key never counts, so skipping stays sound. The CI
  step's `--strict` fails on the warning. Both rules name that proposal for the code and the optional `invalid` list,
  which exist once it lands first (`depends_on`).
- Consumer guidance that names `EVIDENCE_SOURCE_FAILED` as a skipped-check cause (`spec-sync`, `reconcile-reviewer`,
  `CAP-DLV-delivery-workflows`, `packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py`)
  is owned by `SPEC-opt-in-contract-evidence`, which is expected to retire the mandatory coverage audits and lands
  first. Conditional ownership: only if one of these still names `EVIDENCE_SOURCE_FAILED` as a skip cause when this
  Development starts, this Development adds `EVIDENCE_SOURCE_UNAVAILABLE` beside it (in `CAP-DLV-delivery-workflows`
  through the rule's replacement at spec time, since a rule change there is not planned here) and runs
  `uv run devkit sync` for the bundle receipt (`.devkit/installation.json`). Guidance text adds no import from
  `devkit-docs` to `devkit-spec`, so layer separation holds.
