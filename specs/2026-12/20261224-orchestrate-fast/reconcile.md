---
reconcile_id: REC-orchestrate-fast
status: resolved
targets:
  - file: docs/decisions/2026-12/20261224-active-orchestrate-delegation.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: bundles/devkit-essential/README.md
    resolution: modified
formal_docs:
  design: "none: only the skill text and its tests change; no mechanism, stored format or derived identity is added."
  domain: "none: the skill's units and batches are local wording; no registered term, identity or lifecycle changes."
  operations: "none: no command, recovery step or operator action changes in the skill or its tests."
---

# Reconciliation for `SPEC-orchestrate-fast`

| Criterion | Rule of `CAP-DIST-essential-bundle` |
| --- | --- |
| AC-01, AC-03 | `#plain-invocation`; explicit invocation stays in `#skills-preset` |
| AC-02 | `#unit-size`, `#orchestrate-routing` |
| AC-04 | `#active-delegation`, `#early-dispatch`, `#coordination-while-subagents-run` |
| AC-05 | `#broader-delegation-on-request` |
| AC-06 | `#review-timing`, `#bounded-repair`, `#orchestrate-routing` |
| AC-07 | `#batch-comparison` |
| AC-08 | `#one-stance-source`, `#outside-limits` |

- `#orchestrate-routing` loses the inline exception and the comparison of single assignments. The comparison moves to
  `#batch-comparison`. Each new rule has a contract marker in `test_orchestrate_skill.py`.
- `ADR-active-orchestrate-delegation` records the decision. It supersedes nothing: the stance ADR's driver is restored,
  and `ADR-review-triage-loop` still leaves review to an explicit request.
- Section 1 of the capability now names the docs, development and catalog installations, as
  `CAP-DIST-content-packages` and the package dependencies do.
- `docs/architecture/` names `orchestrate` only as part of the `skills` preset, so it stays unchanged. No use case covers
  its dispatch, and no UX document applies.
- `guides/install/bundle-recommendations.md` describes `orchestrate` only as explicitly invoked orchestration, which still
  holds.
- The capability's entrypoints already cover `skills/`. No planned rule, source feedback or deferred work applies.
