---
reconcile_id: REC-area-blockers-overlay
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-blockers-overlay.md
    resolution: modified
  - file: packages/devkit-docs/README.md
    resolution: modified
formal_docs:
  design: "none: no design document covers devkit docs lookup or the active-work discovery; the provider contract and item identity are interface facts owned by CAP-DOCS-document-lookup and CAP-DLV-proposal-planning"
  domain: "none: blocker is a derived view over existing envelope, feedback and depends_on facts; no persisted entity or glossary term is introduced, as for active work"
  operations: "none: a read-only opt-in layer with no configuration, deployment or runbook change; the provider keeps the existing 5-second bound"
---

# [REC-area-blockers-overlay] Reconcile: Area Blockers Overlay for devkit docs area

## Targets

- `CAP-DOCS-document-lookup`: summary, Summary and In-Scope name the blockers overlay; Out-of-Scope names devkit-spec as
  the owner of what blocks a unit; section 3.8 gains `CAP-DOCS-document-lookup#area-blockers` (the notices rule is now
  10); new section 3.9 holds `#blocker-providers`, `#blocker-matching`, `#no-blockers-without-a-provider`,
  `#blocker-provider-failure-isolation`, `#skipped-blocker-sources-reported` and `#blockers-are-read-only`, with the
  plain-data provider contract and the one-line summary normalization; section 4 adds the usage line, the trailing
  `blockers=` field, the `AREA_BLOCKER` line and its order, the JSON `summary.blockers` and `blockers` keys, the
  blockers case of `DOCS_OVERLAY_FAILED` and the `DOCS_BLOCKERS_PARTIAL` row; `entrypoints` adds
  `services/blockers.py`. Code: `features/documents/models/blockers.py`, `services/blockers.py`,
  `features/evidence/usecases/area.py`, `cli/area.py`, `base/errors.py` (the group-neutral `[FIX]` text).
- `CAP-DLV-proposal-planning`: new rules `#blocker-sources`, `#pending-questions-as-blockers`,
  `#held-units-as-blockers`, `#unfinished-dependencies` and `#blocking-feedback` after `#bounded-discovery` (the later
  rules renumber; no citation uses their numbers), the In-Scope sentence, the registration paragraph with the item ID
  and `source` formats and ordering, and `entrypoints` adds `features/scope/services/blockers.py`. Code:
  `features/scope/services/blockers.py` and the shared `discover_work` in `services/active_work.py`.
- `ARCH-05-2-components`: the entry-point group list, the dependency diagram label and the workflow-neutral paragraph
  name `devkit.docs.blockers`; the new feature edge `devkit_spec.features.scope` to `devkit_agt.features.workflow` is in
  `.devkit/architecture.toml` (public module `devkit_agt.features.workflow.services.envelope`), checked by
  `RULE-architecture`.
- `ARCH-04-1-ecosystem-boundaries` and `ARCH-05-1-containers`: the devkit-docs row and relation name all three
  `devkit.docs.*` groups (`ARCH-05-1-containers` named only the status overlay before).
- `ADR-blockers-overlay`: reference repair only: each draft citation in Decision Outcome now cites the written rule ID,
  and the architecture trace drops "(planned edit)"; the decision is unchanged.
- devkit-docs README: the overview names the `devkit.docs.blockers` entry point and its single consumer, and the module
  list names `services/blockers.py` and the `--blockers` layer.

## Planned direction

The targets hold no `[planned]` rule and no `status: planned` document; the drafts were written as current rules
because the change delivers all of them.

## Use cases

No use case cites `devkit docs area` or active work (`PROP-area-blockers-overlay-target` section 2); none changes.

## Source feedback and deferred work

No source feedback is linked. `FB-active-work-drops-docs-root-relative-owns`, filed in Planning, stays open: blockers
inherit the active-work path mapping unchanged (Non-Goal 2, `ADR-blockers-overlay` Risks).
