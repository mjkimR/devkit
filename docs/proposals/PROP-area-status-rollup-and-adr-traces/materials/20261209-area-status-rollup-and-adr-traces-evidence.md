---
id: MAT-area-status-rollup-and-adr-traces-evidence
created_at: 2026-12-09
---

# [MAT-area-status-rollup-and-adr-traces-evidence] Planning Evidence: Area Rollup, ADR Traces and Blockers

Head-pinned at the Planning branch head after `34ed36c4f` (base `0ddb5044c`). Three read-only scouts gathered it;
the envelopes `scout-01` (rollup), `scout-02` (traces and hygiene) and `scout-03` (blockers) record their findings.
Probe scripts stayed in the ignored `scratch/plan-area-status/` path.

## 1. Area rollup (scout-01)

- `devkit docs` has seven commands (`packages/devkit-docs/src/devkit_docs/cli.py:25-38`); no `area` command and no
  `devkit.docs.blockers` group exist.
- `[DOCUMENT_SHOW: ...]` is emitted at `features/evidence/cli/show.py:120-132`, `[ACTIVE_WORK: ...]` at `:133-145`;
  `features/evidence/usecases/show.py:134-150` is the `DocumentLookup` record (no `entrypoints` key).
- `devkit docs evidence` runs collection only when the selection holds a capability with a scoped source
  (`features/evidence/cli/commands.py:72-73`) and already emits per-area rule-status counts (`[EVIDENCE_AREA: ...]`,
  `:133-134`; JSON `summary.areas`, `:94-96`; `features/evidence/usecases/report.py:227, 274`).
- Area membership is the frontmatter `area` only (case-insensitive substring; `features/documents/usecases/browse.py:462`,
  `report.py:274`). Capability, use case, UX, design and domain documents carry `area`; ADR, ARCH, OPS, PROP and SPEC do
  not (0 of 136 ADRs; `devkit docs list decision --area documents` gives `DOCS_LIST_AREA_NO_MATCH`). OPS MUST omit `area`
  (`CAP-DOCS-document-model`, `models/kinds.py:390`). Relation fields: `related_operations`, `related_designs`,
  `related_domains`, `capabilities`/`usecases` (`kinds.py:134-390`); ADRs have none.
- Body reference edges come only from a backticked ID, an `[ID]` bracket or a backticked rule citation
  (`features/documents/models/parse.py:49-52, 219-255`): `refs CAP-DOCS-document-model#archive-placement --direction in`
  omits `ADR-docs-root-archive-placement`, which writes the ID unbackticked.
- `--format` accepts `text|json` only (`packages/devkit-cli/src/devkit_cli/output.py:27-42`); `markdown` exists in no
  command and `ARCH-08-1-agent-output` requires one JSON object (section 4).
- Namespace options are shared by `list` and `search` (`features/documents/cli/commands.py:65-75`); `evidence` and
  `show` have none (`CAP-DOCS-namespaces` 4.2).
- `devkit_docs` features: `documents`, `governance`, `evidence`; `evidence` depends on `documents` and `governance`
  (`.devkit/architecture.toml:97-102`). Rule status lives in `evidence` services, so a rollup in `documents` would form
  a cycle; it fits `evidence` with no new edge. `public_modules` (`:104-116`) lists no `evidence` module.
- `ADR-viewer-reduction` lines 86-87 name a different reconsideration trigger (a recurring reading task the kept views
  do not serve); the file never mentions `markdown`. The draft's citation is corrected in `proposal.md`.

## 2. ADR outcome traces and hygiene (scout-02)

- 136 ADRs: 133 accepted, 3 superseded; all have a Decision Outcome section. 96 ADRs hold 437 arrow clauses.
- Trace forms (first match wins): fully backticked `ID#slug` 143; unbackticked ID plus backticked `#slug` 14;
  ID plus `rule "<title>"` 39 (all planned); backticked ID without slug (section, `§N` or prose) 235; plain ID only 6.
  52 clauses name more than one target; 409 carry an RFC keyword. Target kinds: CAP 472, ARCH 35, ADR 3, RULE 4,
  UC 1, SPEC 1; `RULE-*` resolves to no document.
- `(planned)` markers: 56 clauses in 13 accepted, non-superseded ADRs (13 literal `(planned, MUST)`). All 56 name a
  capability that resolves to an `active` document, so a document-level check would fire on every one.
- Rule level: 14 clauses carry a `#slug` (all resolve, none `[planned]`); 31 carry only rule titles that match a bold
  rule name; 10 carry a title that matches no rule (for example "Validation with warnings" in
  `ADR-warning-contract-validation`); 1 names only a section. A rule-level check fires on 45 and spares 11.
- Arrows that are not traces: 8 tokens in Decision Outcome not followed by an ID (for example "Host → lead → child"),
  2 outside it. Requiring an ID-shaped token that resolves after `→` excludes them.
- `devkit.hygiene` runs only in a whole-workspace `devkit rules check -p hygiene`
  (`packages/devkit/src/devkit_agt/features/rules/usecases/hygiene.py:23`; `CAP-GOV-evaluation-lifecycle` section 3):
  `extension(root)` returns advisories, an `ERROR` is lowered to `WARNING`, nothing fails the run. Providers:
  `worktree-stale` (devkit), `spec-planned-rules` and `spec-rejected-proposals` (devkit-spec); devkit-docs registers
  none but already imports `devkit_agt` rule machinery (`features/governance/usecases/decision_supersession.py:7`).
- Notice codes carry an owner prefix (`DOCS_*`, `SPEC_*`, `WORKTREE_*`); no `ADR_TRACE*` code exists.
  `ADR-rule-markers` clause 8 chose a `devkit.hygiene` extension over a hygiene-phase rule for planned-rule notices.

## 3. Blockers extension point (scout-03)

- `devkit.docs.active_work` (`features/documents/services/active_work.py:24, 42-84`) reuses the generic
  `call_extensions` (`packages/devkit-core/src/devkit_core/core/extensions.py:66-80`); items carry `id`, `kind`
  (`proposal|spec`), `status`, `ref`, `paths[{path, via}]` and attach by exact document path
  (`CAP-DOCS-document-lookup#document-level-matching`). No blocker-like field exists.
- Extending the overlay would change `show` and `list --active-work` output and filter semantics
  (`CAP-DOCS-document-lookup#list-opt-in`); `ADR-active-work-overlay` already chose a typed group over a text overlay.
- Sources: open feedback with `severity` `critical|blocked|workaround|noise` (`features/documents/usecases/browse.py:36-37`)
  is index-only but maps to an area only through its bundle's proposal or spec; an unresolved `depends_on` of an open
  proposal is computed nowhere today (checked only at handoff, `devkit_spec/features/proposals/usecases/handoff.py:1362-1406`);
  workflow problems and pending questions come from envelopes (`devkit_agt/features/workflow/models/envelope.py:357-416`)
  and need per-unit Git tree reads for branch tips, like the active-work provider (5 s budget).
- `ARCH-04-1-ecosystem-boundaries` (package table) and `ARCH-05-2-components` (entry-point group list and the
  workflow-neutral paragraph) name only the two existing `devkit.docs.*` groups; a third group changes both.
  `DOCS_OVERLAY_FAILED` text (`devkit_docs/base/errors.py:102-107`) names only the two groups.
