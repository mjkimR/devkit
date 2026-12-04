---
reconcile_id: REC-rule-status-lookup
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document describes document lookup, contract evidence or rule status (rg evidence over docs/designs matches only delivery and distribution text); the command adds no mechanism beyond its capability interface"
  domain: "none: no DOMAIN document covers documents or evidence; rule status is a computed value whose definition lives in the glossary row and CAP-DOCS-contract-evidence 3.4"
  operations: "none: no operations document routes document lookup or pytest collection; the command persists nothing and adds no operational route"
---

# Reconciliation: `SPEC-rule-status-lookup`

## Contract comparison

The targets follow `PROP-rule-status-lookup-target` and the diff `96da3f0d8..HEAD`.

- `CAP-DOCS-contract-evidence`: title and summary name rule status and `devkit docs show`; section 2 moves computed
  status and the lookup into scope and adds the lifecycle `status` exclusion. 3.3 rule 1 states the working tree and
  `head`; new rule Status in the report matches `usecases/report.py` (`RuleEvidence.status`, `EvidenceReport.statuses`)
  and `cli/commands.py`. 3.4 Computed status, No stored status and Status is data match `services/status.py`
  (`rule_status`, `STATUSES`). 3.5 Rule arguments only, One collection per call, Lookup without collection, Decisions
  cited in the rule, Rule entrypoints, Rule tests, Rule text as written and Lookup is data match `usecases/show.py`,
  `services/entrypoints.py` and `cli/show.py`. Section 4 gives the `show` signature, both text outputs, both JSON
  objects (including the `{"errors", "notices"}` form on argument errors, a spec assumption), exit codes and the two
  new warnings; section 5 adds the `statuses` key and a `show` example. Verified by
  `tests/unit/features/evidence/test_status.py`, `test_entrypoints.py`,
  `tests/integration/features/evidence/test_report.py`, `test_show.py` and the e2e `test_evidence.py`; every new rule
  has at least one `contract` marker test (`devkit docs evidence CAP-DOCS-contract-evidence --uncovered` lists none
  after the review fix).
- `CAP-DOCS-document-lookup`: Out-of-Scope names computed rule status and `devkit docs show` as owned by
  `CAP-DOCS-contract-evidence`; rule 3 (no rule `status` in `resolve`) is unchanged and still holds.
- `CAP-TRACE-code-entrypoints`: section 1 and 3.1 admit the rule-level `Entrypoints:` line under the same path
  contract (files only); section 2 excludes it from the reverse query and `RULE-code-entrypoints`, which are unchanged.
- `ARCH-05-2-components`: the devkit-docs node label and the `devkit_docs.features.evidence` table row name rule
  status and `docs show`. The new feature edge evidence → `devkit_docs.features.governance` is declared in
  `.devkit/architecture.toml`; the ARCH document lists no per-feature edges, so no edge text changes.
- Glossary: new term Rule status in section 2.
- `CAP-HARN-command-mount` (scope extension of Task 5, reconcile-check-01 finding 1): the 4.2 subcommand catalog
  gains `devkit docs evidence`, `show` → `CAP-DOCS-contract-evidence`.
- `ARCH-05-1-containers` 2.4 lists the `devkit docs` CLI as `resolve`, `refs`, `list`, `search`; it already omitted
  `evidence` and `supersession` before this change. `docs/architecture/` outside `ARCH-05-2-components` is not in this
  spec's write scope and cannot be admitted as an extension, so the drift is filed as
  `FB-docs-cli-list-in-containers-view-drift` for a later change.

Support, not Living Spec targets: `.devkit/architecture.toml` (the edge), `packages/devkit-docs/README.md` (command
overview and module map), the docs bundle `capability-writing` (the opt-in `Entrypoints:` line) and bundle
`AGENTS.md` (the `devkit docs show` line), and the sync output `.devkit/installation.json`.

## Planned rules

`devkit docs refs SPEC-rule-status-lookup --direction in` lists no capability rule marked for this spec, so no marker
is removed.

## Not changed

- `devkit docs resolve`, `refs` and `list`, `RULE-code-entrypoints` and `RULE-document-reference` (Non-Goals 3 and 4).
- `CAP-DOCS-document-model`: the rule record already carries `marker` and `work` from `SPEC-planned-rule-markers`.

## Entrypoints

`devkit spec entrypoints derive` proposes no change to apply: `CAP-DOCS-contract-evidence` already declares
`packages/devkit-docs/src/devkit_docs/features/evidence/`, which covers every new module (`declared=1`). The other
candidates are rejected: `.devkit/architecture.toml`, the README and the bundle files are configuration and guidance,
the test directories are tests, and `devkit_docs/cli.py` is the hub of every `devkit docs` command, not a doorway of
one capability. `CAP-DOCS-document-lookup` and `CAP-TRACE-code-entrypoints` were touched only for scope wording.
