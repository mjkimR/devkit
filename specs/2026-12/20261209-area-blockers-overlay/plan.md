---
id: PLAN-area-blockers-overlay
spec: SPEC-area-blockers-overlay
---

# Technical Plan: `SPEC-area-blockers-overlay` Area Blockers Overlay for devkit docs area

## 1. Constitution & Invariant Review

None conflicts. `ADR-blockers-overlay` (accepted, promoted at handoff) records the typed group, its single consumer and
the devkit-spec provider on the active-work branch pass. `ARCH-05-2-components` holds: devkit-docs imports no
devkit-spec and reads no branch (`CAP-DOCS-document-lookup#no-overlay-without-a-provider` keeps its meaning for the new
layer); the group contract sits in `devkit_docs.features.documents` beside the active-work contract, the area layer in
`devkit_docs.features.evidence`, which already depends on `documents`, so devkit-docs gains no feature edge. The one
new edge, `devkit_spec.features.scope` to `devkit_agt.features.workflow`, goes through the declared public module
`devkit_agt.features.workflow.services.envelope`. `ADR-active-work-overlay` and `ADR-area-rollup` are not superseded:
`show`, `list` and the existing `area` layers keep their behavior, and the only change to default `area` output is the
trailing `blockers=-` field (`ADR-area-rollup` follow-up names this layer).

## 2. Architecture Overview & Impact

- Target Area: `capabilities/documents/`.
- Target Docs Blueprint: `PROP-area-blockers-overlay-target` (Living Spec targets for this plan and reconcile.md).
- `devkit_docs.features.documents`: `models/blockers.py` (validated provider result, kinds) and
  `services/blockers.py` (`BLOCKERS_GROUP = "devkit.docs.blockers"`, `collect_blockers(index)`), exported from the
  feature package.
- `devkit_docs.base.errors`: `BlockersPartialNotice` (`DOCS_BLOCKERS_PARTIAL`, `NOTICE`); `OverlayFailedWarning` gains
  the blockers case in its docstring and a group-neutral `fix`.
- `devkit_docs.features.evidence`: `usecases/area.py` (`blockers` argument, `AreaBlocker`, `AreaRollup.blockers`,
  `summary.blockers`) and `cli/area.py` (`--blockers`, `AREA_BLOCKER` lines, JSON `blockers`).
- `devkit_spec.features.scope`: `services/active_work.py` exposes its unit discovery and source selection as one
  internal function both providers call (the active-work output stays identical); `services/blockers.py` (`blockers`)
  is the new provider, registered in `packages/devkit-spec/pyproject.toml` under `devkit.docs.blockers` as
  `spec = devkit_spec.features.scope.services.blockers:blockers`.
- `.devkit/architecture.toml`: `feature_dependencies.scope` adds `devkit_agt.features.workflow`.
- Planned boundaries: `docs/capabilities/documents/`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`,
  `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`, `docs/architecture/ARCH-05-1-containers.md`,
  `docs/architecture/ARCH-05-2-components.md`, `packages/devkit-docs/README.md`, `.devkit/architecture.toml`,
  `packages/devkit-docs/src/devkit_docs/`, `packages/devkit-docs/tests/`, `packages/devkit-spec/src/devkit_spec/`
  (its `bundles/` excluded), `packages/devkit-spec/tests/`, `packages/devkit-spec/pyproject.toml`;
  `docs/decisions/2026-12/20261209-blockers-overlay.md` for reference repair only. Excluded: `packages/devkit-viewer/`,
  `packages/devkit/`, other `docs/decisions/` files, `docs/proposals/`.

## 3. Component & Interface Design

```text
devkit docs area AREA --blockers
  └─ AreaRollupUseCase(blockers=True) ── collect_blockers(index) ── call_extensions("devkit.docs.blockers")
                                                                        └─ devkit_spec ... blockers:blockers(root, documents)
                                                                              ├─ active-work discovery (checkout + plan-*/dev-* tips, 5 s)
                                                                              ├─ collect_envelopes(lazy readers).hold()
                                                                              ├─ depends_on vs completed SPECs of the index
                                                                              └─ open critical/blocked feedback of the index
```

Provider result (plain data, validated by devkit-docs; anything else is `ValueError` and `DOCS_OVERLAY_FAILED`):

```python
{"items": [{"id": str, "kind": "problem" | "question" | "dependency" | "feedback",
            "summary": str, "source": str, "paths": [str, ...]}],
 "skipped": [{"source": str, "reason": str}]}
```

`id`, `summary` and `source` are nonempty text, `paths` a list of text; devkit-docs collapses whitespace in `summary`
to one line. `collect_blockers` attaches each item to every indexed document whose path equals one of its `paths`,
keeps a blocker ID once from the provider loaded first, and returns the blockers with their document IDs plus notices.

Area output:

- `AREA_SUMMARY` appends `blockers=<n>` last: the count of distinct blockers attached to at least one area document,
  `-` without `--blockers`.
- `[AREA_BLOCKER: <blocker ID> kind=<kind> doc=<document ID> source=<source> summary=<text>]`, one per blocker and
  area document, after the `AREA_OPS` lines, ordered by document ID then blocker ID.
- JSON: `summary.blockers` (`null` without the flag); top-level `blockers` after `operations`: `null` without the flag,
  else `[{"id", "kind", "summary", "source", "documents"}]` ordered by ID, `documents` the area document IDs ordered.

Provider item identity (owned by `CAP-DLV-proposal-planning`, registration paragraph): `<unit ID>:<envelope file
name>#<question id>` (question), `<unit ID>:<envelope file name>` (problem, malformed worker),
`<unit ID>:depends_on:<target ID>` (dependency), the feedback ID (feedback). `source` is `<ref>:<path>` for a branch
read and the workspace-relative path for the checkout. Items are ordered by ID; skipped sources are deduplicated in
order.

Design, domain and operations: design is affected as the target-docs table states (`CAP-DOCS-document-lookup` owns the
group contract, `CAP-DLV-proposal-planning` the sources and identity, `ARCH-05-2-components` the group list; verified
by tests and `devkit rules check`). Domain is unaffected: "blocker" is a derived view over existing envelope, feedback
and `depends_on` facts with no persisted entity. Operations is unaffected: read-only, no configuration, deployment or
runbook change; the provider keeps the existing 5-second bound.

## 4. Error Handling & Edge Cases

- A provider that fails to load, raises or returns a malformed result: its whole result is left out with one
  `DOCS_OVERLAY_FAILED` warning (`extension: <name>`); exit `1` under `--strict` like any warning.
- Skipped sources: one `DOCS_BLOCKERS_PARTIAL` notice per provider listing `<source>: <reason>`; exit unchanged.
- No provider: empty layer, no notice, `blockers=0`.
- Provider side: a branch not read within the bound, unreadable or ambiguous is skipped as in active work; a unit whose
  envelope directory cannot be listed or read (Git error, timeout, input limit) is skipped as `<ref>:<unit>` or
  `<unit>`; a malformed `worker` file is a `problem` item; a missing `envelopes/` directory holds nothing. Outside Git
  only the checkout is read.

## 5. Verification & Test Plan

- devkit-docs unit tests: `tests/unit/features/documents/test_blockers.py` (result validation, matching, dedup,
  failure isolation, partial notice) (AC-01, AC-02).
- devkit-docs integration tests: `tests/integration/features/evidence/test_area_blockers.py` with fake providers
  (AC-01, AC-02) and a show/list non-call check (AC-03); the existing area, show and list tests stay green (AC-03).
- devkit-spec integration test: `tests/integration/features/scope/test_blockers.py` on a Git fixture repository
  (AC-04); the existing `test_active_work.py` stays green.
- `uv run devkit rules check`, `just check`, `just lint-check`, the architecture tests and `just test-affected`
  (keeping its `mode=full` fallback) (AC-05); `uv run devkit sync --check`, `uv run devkit generated check`.
