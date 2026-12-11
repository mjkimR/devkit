---
reconcile_id: REC-dist-global-scope
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-global-scope.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-manifest-spec.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
    resolution: modified
  - file: docs/architecture/ARCH-05-4-distribution-components.md
    resolution: modified
  - file: docs/domain/distribution/DOMAIN-bundle-selection-and-installation.md
    resolution: modified
  - file: docs/operations/OPS-distribution-sync.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: guides/INSTALL_GUIDE.md
    resolution: modified
  - file: packages/devkit-dist/README.md
    resolution: modified
related_domains: [DOMAIN-bundle-selection-and-installation]
related_operations: [OPS-distribution-sync]
formal_docs:
  design: "none: DESIGN-distribution-file-directory-replacement describes the replacement mechanism of transaction.apply_changes, which the global scope calls unchanged at another root through Layout; searched docs/designs for installation root, HOME, global and projection: no other design describes the paths or the transaction"
---

# Reconcile: `SPEC-dist-global-scope`

## Targets

- `CAP-DIST-global-scope` (new, `status: active`): the 20 rule drafts of `target-docs.md` written as current rules,
  with the Interface table and the destination table. Development additions, each matching the implementation:
  rule 9 (refusal writes nothing, not even the lock or the state directory), rule 13 (by command: sync, add and
  remove stop naming every link; a link at a state-directory component, `transient/`, `managed/` or a state file
  stops every global command; a link deeper under `managed/` on the path of a file the receipt, selection or deployed record
  names is a managed path that `status --global` reports under `errors` and `--bundles` does not check, and other
  links there are neither checked nor reported; `--recover` stops on a journaled link), the complete Errors and
  Notices rows (`RECEIPT_INVALID`, `BUNDLE_PACKAGE_INVALID`, `NOT_SYNCHRONIZED`, `PRESENTATION_LANGUAGE_UNSUPPORTED`), rule 12 (`--check`, `--dry-run` and
  `status --global` write nothing; a pending journal stops a sync with no config or receipt), rule 14 (citation under
  the home directory with a leading `//` collapsed; a non-absolute HOME is `ARGUMENT_INVALID`), rule 15 (installation
  steps address the environment running `devkit`; `~/` targets; result fields stay home-relative), rule 16 (overlap
  order and one `[DETAIL]` per skill), rule 17 (an undeterminable home reports nothing), rule 18 (one `[DETAIL]` per
  bundle, the environment last). Sources: `usecases/global_sync.py`, `services/installation/global_scope.py`,
  `services/installation/receipt.py`, `cli/selection.py`, `cli/output.py`, `models/layout.py`, `models/settings.py`.
- `CAP-DIST-manifest-spec`: `global_eligible` in the skill and subagent kind bullets, the manifest example and rule 2
  **Global eligibility key** (the `target-docs.md` draft, with the non-boolean case `services/bundles/manifest.py`
  also refuses).
- `CAP-DIST-agent-projections`: lead paragraph and **Host configuration boundary** point to `CAP-DIST-global-scope`
  for user-global destinations, as drafted; the Role Contract Format paragraph names the global citation rule.
- `CAP-DIST-sync-and-transactions`: receipt path base (relative to the installation root, the home directory at
  global scope), owned destinations at global scope, and the section 3 lead, as drafted.
- `CAP-DIST-workspace-ownership`: section 2 lead, as drafted.
- `CAP-DIST-context-and-playbooks` **Agent-facing invocation**: one sentence scoping the `uv run devkit` MUST to
  project installations, naming the global exception by rule ID. Not in the `target-docs.md` list; added because D1
  (bare `devkit <verb> --global` advisories) otherwise contradicts this MUST. The decision behind it has no ADR yet:
  `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` still says "on every path"; the follow-up is
  `FB-global-scope-adr-follow-up` (`docs/decisions/` is outside this run's write scope).
- `ARCH-05-4-distribution-components`: principle 2 sentence and principle 6 **Global scope reuse**, as drafted.
- `docs/development/reference/distribution.md`: section "User-global scope" (tool installation in the requirement
  forms of `ARCH-05-3-command-plugins`, state, destinations, selection, flags, output forms, refusals that write
  nothing), `GLOBAL_SKILL_OVERLAP` and `GLOBAL_BUNDLE_DOWNGRADE` notice rows,
  `GlobalAssetIneligibleError` error row. `test_documented_codes.py` checks the codes.
- `docs/steering/glossary.md`: **User-global scope** row (no Avoid entries, so no synonym cluster is needed).
- `guides/INSTALL_GUIDE.md`: "User-global installation" section (tool installation with the Git requirements or
  wheel paths of Step 3, never a bare package name) and a `GLOBAL_SKILL_OVERLAP` troubleshooting row.
- `packages/devkit-dist/README.md`: the tool-installation paragraph and the context-prerequisite eligibility note.

Planned markers: `CAP-DIST-global-scope` was created `status: active`; no `[planned]` rule exists in the targets
(`rg "\[planned" docs/capabilities/distribution` lists none in these files).

Links: the new and edited Markdown links (`../../development/reference/distribution.md#user-global-scope`,
`../docs/development/reference/distribution.md#user-global-scope`) resolve to the new section heading;
`devkit rules check` passes.

Entrypoints (`devkit spec entrypoints derive`): `CAP-DIST-global-scope` already declares its doorways
(`usecases/global_sync.py`, `services/installation/global_scope.py`, `models/layout.py`, `models/settings.py`,
`cli/selection.py`); the other capabilities gained pointer sentences only, so no candidate was applied.

## Design, domain and operations

- Design: none (frontmatter reason).
- Domain: `DOMAIN-bundle-selection-and-installation` gains the relationship row "Installation scope" (separate
  selections, receipts and destinations; one asset in both scopes, reported by the overlap notice; eligibility as an
  authored manifest fact). Source: `models/layout.py` (`GLOBAL_LAYOUT`), `services/installation/global_scope.py`.
- Operations: `OPS-distribution-sync` gains the routing row for `WORKSPACE_UNSAFE` or `SYNC_CONFLICT` at a global
  destination. Source: `usecases/global_sync.py` (`_links_error`, `_conflict_error`).

## Deferred work and source feedback

- No deferred work: every task is checked and no AC is partial.
- `FB-global-scope-adr-follow-up` carries the two decision-record repairs this run could not write
  (`docs/decisions/` is outside its write scope): the reference repair of `ADR-dist-global-scope-root`, which still
  cites the written drafts by name (spec-sync step 1; reconcile-check-01 #2), and the record of the D1 exception to
  `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` (review-01 #10, reconcile-check-01 #3). The ADR is
  therefore not a target of this record.
- Checked and left unchanged: the devkit bundle instruction `in-repo-bundle.md` lists selected authoring choices
  (`invocation`, `context_prerequisite`), not every manifest key, and no shipped bundle sets `global_eligible` yet
  (D11: `PROP-dispatch-package` sets the first); `ARCH-08-2-resource-taxonomy` consumption states the workspace
  context-loading duty, which eligible global skills never carry (no generated prerequisite).
