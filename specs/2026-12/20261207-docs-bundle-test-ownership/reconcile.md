---
reconcile_id: REC-docs-bundle-test-ownership
status: resolved
targets:
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
formal_docs:
  design: "none: the diff changes only test files and test helpers under packages/devkit-docs/tests and packages/devkit-spec/tests; no mechanism, format or derivation changes"
  domain: "none: no domain concept, term or relationship changes; tests move between packages"
  operations: "none: no runtime, command, deployment or failure routing changes"
---

# Reconcile: `SPEC-docs-bundle-test-ownership`

## Living Spec impact

The change moves tests; no behavior, capability rule, use case or architecture statement changes. Current-state
documents that name a moved test by path:

- `CAP-HARN-agent-guidance` section 4.3, **Instruction headers**: "Check:
  `packages/devkit-spec/tests/integration/bundles/spec/test_writing_guidance.py` (docs bundle)". The check
  (`test_every_instruction_header_names_its_trigger_within_the_budget`) now lives in
  `packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py`. **Modified**: that one line now
  cites the devkit-docs path; nothing else in the file changed. The Host granted this exact path after `worker-01`
  recorded the denied write as its problem; the `resolution` envelope closes it.

Citations that stay correct:

- `CAP-DLV-delivery-roles` (its role file rules, `CAP-DLV-delivery-roles#spawn-by-role-file` among them, and the
  model level paragraph) cites
  `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py` for spec role files; those tests stay
  (class (b)). The two moved tests assert docs generic subagent host blocks, which `CAP-DIST-agent-projections`
  already cites in `packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py`.
- `CAP-HARN-agent-guidance` (its milestone anti-rot review rules) cites
  `packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py` for the spec milestone
  completion procedure; that part stays.
- Decision records (`docs/decisions/`) that name test paths describe the state at decision time and are not
  current-state contracts; they stay as written.
- `@pytest.mark.contract` markers moved with their tests unchanged; the evidence index is computed from collection,
  so rule evidence follows the new location.

## Source feedback

- `FB-docs-bundle-guidance-pinned-from-spec-tests`: `resolved`, Disposition names `SPEC-docs-bundle-test-ownership`;
  verified by the moved tests passing in `devkit-docs`, the full `devkit-docs` and `devkit-spec` suites, the
  audit-hook inventory and the assertion comparison (`review-01`, `reverify-01`).

## Deferred work

None inside the agreed scope. Observed outside it: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py:76`
reads the spec bundle's `AGENTS.md.jinja` from a devkit-docs test (the reverse direction of the source feedback);
unchanged by this spec.
