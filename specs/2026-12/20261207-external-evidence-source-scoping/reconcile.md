---
reconcile_id: REC-external-evidence-source-scoping
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/development/ci-cd.md
    resolution: modified
  - file: docs/development/reference/viewer.md
    resolution: modified
  - file: guides/INSTALL_GUIDE.md
    resolution: modified
  - file: packages/devkit-docs/README.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document under docs/designs/ states evidence collection, evidence sources or contract-index; the source run, routing and degradation stay in CAP-DOCS-contract-evidence section 3.7"
  domain: "none: no DOMAIN document under docs/domain/ mentions contract-index, an evidence source or devkit docs evidence; the one search hit, DOMAIN-bundle-selection-and-installation, means sync receipt evidence"
  operations: "none: OPS-assignment-attention-routing, the only operations document, covers assignment routing, not evidence collection or worktree setup"
---

# Reconciliation: `SPEC-external-evidence-source-scoping`

## Contract comparison

The targets follow the diff `64a257cf7..HEAD`; the blueprint is `PROP-external-evidence-source-scoping-target`.

- `CAP-DOCS-contract-evidence`: every planned rule of this spec landed and lost its marker, and each replaced rule was
  deleted with its replacement renamed to it and moved to its place, so the rule IDs `evidence-report`,
  `lookup-without-collection`, `evidence-sources`, `source-run`, `source-validation` and `source-failure` stay.
  - 3.3 rule 1 **Evidence report** runs "the evidence sources 3.7 rule 2 runs for its selection" and matches
    `EvidenceReportUseCase.execute`, which passes the capability IDs of the selection after `ID` arguments and
    `--area` to `CollectEvidenceUseCase.execute(root, index, capabilities)`.
  - 3.5 rule 3 **Lookup without collection** keeps the four failure codes (`_UNCOLLECTED` in `usecases/show.py`
    unchanged); rule 14 **Lookup with an unavailable source** (moved to the end of 3.5, after the active-work planned
    rules 9 to 13, so their numbers stay) matches the `else` branch that returns each `UnavailableSource.notice` and
    `RuleLookup.uncollected_scope`.
  - 3.7 now reads 1 **Evidence sources** (`parse_sources` and `_capabilities` in `services/sources.py`), 2 **Source
    run** (`EvidenceSource.runs_for`), 3 **Source index** (unchanged), 4 **Source validation** (`source_keys` returns
    dropped links as `InvalidLink(source=<name>)`; `collect.py` adds the source's own `invalid` items; the report
    warns each through `_marker_notice`; `show` ignores `invalid`), 5 **Source failure** (`collect.py`: start error
    without `missing`, exit other than `0` and `69`, missing or malformed index), 6 **Source in the report**
    (unchanged, "every source that ran"), 7 **Source scope enforcement** (`EvidenceSource.covers`, code
    `SOURCE_OUT_OF_SCOPE` in `models/errors.py`), 8 **Unavailable source** (`SourceRun.missing` from `shutil.which`
    in `repositories/sources.py`, `UNAVAILABLE = 69` and `_unavailable` in `collect.py`,
    `EvidenceSourceUnavailableWarning`), 9 **Status without a source** (`scoped_status` in `services/status.py`,
    `EvidenceIndex.uncollected`) and 10 **Uncollected in the summary** (`EvidenceReport.uncollected`, `uncovered`
    without it, the `--uncovered` filter and `uncollected` in `cli/commands.py`). The cross-references were
    renumbered as the blueprint lists.
  - Restatements: 3.4 rule 1 ends with the 3.7 rule 9 exception; 3.3 rule 6 counts per status only the rules that
    have one; the "add up to `rules`" sentence lives in section 4.3, not 3.4 rule 3 (**Status is data** carries no
    sum at this base), and now names `uncollected`.
  - Sections 1, 2 and the frontmatter summary, 4.3 (`status=<status|->`, `uncollected=<n>`, the area-line count
    statement), 4.4, 4.5 (`uncollected`, nullable `status`, a source's `invalid` list read, the scoped repository
    example), 4.6, 4.7 (new `EVIDENCE_SOURCE_UNAVAILABLE` row; `EVIDENCE_SOURCE_FAILED` narrowed to rule 5;
    `EVIDENCE_MARKER_INVALID` extended to source keys with `EVIDENCE_SOURCE_OUT_OF_SCOPE`; `DOCS_CONFIG_INVALID`
    extended to `capabilities`) and 5 (an unavailable scoped source with one uncollected rule) follow the blueprint.
  - Compatibility edit of another work item's planned rule: 3.3 rule 10 **Status in the report without work**
    (`PROP-decouple-planned-rule-markers`), which replaces 3.3 rule 6, got the same two phrases as rule 6 (per status
    only the rules that have one; an uncollected rule aside), so its landing does not drop this spec's behavior. Its
    marker and the rest of its text are unchanged. Folding this spec's replacements renumbered that proposal's
    planned rules 3.3 rule 11 to 10 and 3.5 rule 16 to 15; the rule names, which its blueprint lands by, are
    unchanged, and its blueprint (`docs/proposals/`, outside this write scope) still lists the old numbers for the Host
    to hand on.
- `CAP-VIEW-repository-viewer` section 6.1: the introduction names `just viewer install`, the unavailable case and
  the scope; **Frontend contract tags** (rule 1, ID `frontend-contract-tags` kept, so the existing Vitest tag still
  resolves) is the opt-in text; **Unavailable frontend source** (rule 5) matches `scripts/viewer.sh` (checks `node`
  then `node_modules` before the generic install check, exit `69`); **Contract tags in CI** (rule 6) matches the CI
  `viewer` job (`just init`, `just viewer install`, `uv run --no-active devkit docs evidence --strict --limit 1`;
  `--limit` pages only the output, the selection stays the default). Rule 4 **No focused tests in evidence** keeps
  its non-zero exit, which is `1` in `contract-index.ts`, never `69`.
- Repository files, guides and template: `.devkit/config.toml` (`capabilities = ["CAP-VIEW-repository-viewer"]`,
  `[worktree] setup = "just init"`), the template in `features/documents/repositories/config.py`,
  `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md`, `docs/development/ci-cd.md` (new **Viewer Contract
  Tags** row) and `docs/development/reference/viewer.md` (exit `69`, the warning and failure codes, no worktree-setup
  install) describe the delivered behavior.
- `docs/steering/glossary.md` (recorded scope extension): the **Rule status** entry names the uncollected no-status
  state of `CAP-DOCS-contract-evidence` 3.7 rule 9, which `PROP-living-spec-guidance-cleanup` assumption A3 expects
  this spec to describe.
- 3.7 rule 9 reads "a counted test or 3.4 rules 1 and 5 give it `planned` or `partial`", so a markerless rule of a
  `status: planned` capability keeps `planned`, as `scoped_status` does (reconcile-check-01 finding 2).
- ADRs: the four promoted ADRs and the "Superseded in part" lines were written at handoff; nothing changed here. Their
  restatement traces keep the planned names, as the landed sibling ADRs do.

## Unaffected, with reason

- `CAP-DOCS-namespaces`: section 3.1 checks only the `evidence` table's shape; entry keys belong to
  `CAP-DOCS-contract-evidence` 3.7 rule 1, and `read_docs_config` was not changed.
- `CAP-WT-task-worktrees`: `WORKTREE_SETUP_FAILED` behavior is unchanged; only this repository's `setup` value changed.
- `CAP-DLV-delivery-workflows`, the `spec-sync` skill, the `reconcile-reviewer` role and
  `packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py`: none names
  `EVIDENCE_SOURCE_FAILED` at the handoff base (`rg` over `packages/devkit-spec` and `docs/capabilities/delivery`
  finds none), so the conditional boundary and `.devkit/installation.json` were not used and `devkit sync` wrote
  nothing.
- Architecture: no package, feature, layer or feature edge was added; `features/evidence/` keeps its layers
  (`ARCH-05-2-components`).
- Use cases: no `UC-` document describes evidence collection (`related_usecases: []`).

## Before and after

Baseline: the Planning measurement recorded in `PROP-external-evidence-source-scoping-target` ("Before and after"),
since this worker never checks out the base. Head measurements on this worktree (`3ffad6a41` code):

| Need | Before (Planning) | After (head) |
| --- | --- | --- |
| `devkit docs evidence --area documents` | runs the `viewer` source; `EVIDENCE_SOURCE_FAILED` without `node_modules` | exit `0` in 2.5 s; the `viewer` source is not run (full report: 10.9 s with it) |
| `devkit docs evidence CAP-VIEW-repository-viewer --strict` with no `node` on `PATH` | `EVIDENCE_SOURCE_FAILED`, exit `2` | report with `EVIDENCE_SOURCE_UNAVAILABLE`, `uncollected=32`, exit `1` (`0` without `--strict`) |
| `devkit docs evidence --strict --limit 1` with the frontend dependencies | not run in CI | exit `0`, `uncollected=0`, no warning |

## Entrypoints

`devkit spec entrypoints derive` proposed 25 new pairs; none was applied. `CAP-DOCS-contract-evidence` already
declares `packages/devkit-docs/src/devkit_docs/features/evidence/`, the doorway of every change; the other candidates
are configuration, tests, guides or helpers. `CAP-VIEW-repository-viewer` rules 3 to 6 carry rule-level
`Entrypoints:` lines for `scripts/viewer.sh` and `.github/workflows/ci.yml`, so its frontmatter needs no addition.

## Deferred work and source feedback

None deferred. The spec carries no source feedback; `FB-shared-rule-with-planning-dependency` (raised in Planning)
stays open for the Host's feedback sweep.
