# Evidence at the Planning head (turn 1)

Head-pinned facts from `scout-01`, `scout-02` and `scout-03`, rechecked at worktree HEAD `269ee7dae` (base
`9909a08a7`).

## devkit-docs

- `devkit docs area` is `devkit_docs.features.evidence` (`cli/area.py`, `usecases/area.py`). Options:
  `--with-evidence`, `--active-work`, `--namespace`, `--all-namespaces`. `AREA_SUMMARY` fields: `caps active planned
  rules planned_rules partial_rules docs adrs ops`. JSON keys: `area, summary, capabilities, documents, decisions,
  operations, notices`; `active_work` is `null` without `--active-work`.
- The active-work loader (`features/documents/services/active_work.py`) calls providers through
  `devkit_core.core.extensions.call_extensions` in (name, value) order, matches exact indexed paths, keeps one work ID
  per document from the first provider, drops a failing provider with `DOCS_OVERLAY_FAILED` and reports skipped
  sources with `DOCS_ACTIVE_WORK_PARTIAL`. The `DOCS_OVERLAY_FAILED` fix text names the two existing groups
  (`base/errors.py:119-126`).
- No code names `devkit.docs.blockers`, `--blockers`, `AREA_BLOCKER` or `blockers=`.

## devkit-spec and devkit-agt

- The active-work provider (`devkit_spec.features.scope.services.active_work`) reads the checkout's units and the tips
  of local `plan-*` and `dev-*` with a 5-second deadline; it reads status, `target-docs.md` targets, `reconcile.md`
  targets and `boundaries.owns` entries under `docs/`, and no envelope or `depends_on`.
- Envelope hold state is `Envelopes.unresolved_problems` and `Envelopes.pending_questions`
  (`devkit_agt/features/workflow/models/envelope.py:357-379`); `collect_envelopes((name, loader) pairs)` is exported by
  the public module `devkit_agt.features.workflow.services.envelope`, so a provider can feed it `git show` loaders.
  The scope feature has no edge to `devkit_agt.features.workflow` today (`.devkit/architecture.toml:124`);
  devkit-spec already depends on devkit-agt.
- `depends_on`: handoff checks shape, existence and cycles, never resolution; completed SPEC targets are terminal.

## Counts at HEAD

| Source | Count | Note |
| --- | --- | --- |
| Open feedback with severity `critical` or `blocked` | 0 | 0 of 122 feedback files ever used either value; 16 open (8 `noise`, 8 `workaround`) |
| Open feedback whose `target` names a document ID | 2 of 16 | `target` is free text: 79 paths, 19 commands, 18 prose, 6 IDs across 122 |
| Unresolved `depends_on` of an active unit | 0 | 35 units declare it, every target a completed SPEC |
| Unresolved problems on local branch tips | 0 | 4 `plan-*`, 0 `dev-*` branches |
| Pending questions on local branch tips | 2 | `PROP-host-only-delivery-model` `worker-02` q1, q2 at the scout snapshot (an `answer-02` landed on that branch later); its `target-docs.md` lists 28 targets |

An index-only source reports nothing at HEAD; the branch pass reports the two pending questions.

## Concurrent Planning

- `PROP-volatile-remarks-store` adds `--with-remarks`, `remarks=` and `drifted=` to `AREA_SUMMARY` and an
  `AREA_REMARK` line, owns the same devkit-docs and devkit-spec sources and `.devkit/architecture.toml`, and states
  that `devkit.docs.blockers` belongs to `SPEC-area-status-rollup-and-adr-traces`; that SPEC's `target-docs.md`
  defers the group to this proposal.
- `PROP-viewer-area-status-view` consumes `devkit docs area --format json`, changes no `area` behavior and excludes
  `--active-work` because `CAP-VIEW-repository-viewer` forbids Git reads on content requests.

## Gap noticed

`boundaries.owns` entries are written docs-root-relative (`capabilities/documents/`,
`architecture/ARCH-04-1-ecosystem-boundaries.md`), while `CAP-DLV-proposal-planning#active-proposals` maps only file
entries under `docs/`, so `owns` contributes no path for current proposals. Blockers share that mapping; recorded as
feedback, not changed here.
