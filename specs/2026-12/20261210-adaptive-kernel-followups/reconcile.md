---
reconcile_id: REC-adaptive-kernel-followups
status: pending
targets:
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
formal_docs:
  design: "none: no design document describes the subagent-type example or pytest marker declarations; rg over docs/designs finds neither"
  domain: "none: no domain term is introduced or renamed; the change rewords one example and one configuration rule"
  operations: "none: the smoke script and its stage layout are unchanged; no operations document states the marker declaration"
---

# Reconcile: `SPEC-adaptive-kernel-followups`

## Living Spec impact

- `CAP-HARN-agent-guidance`, skill-local delegation paragraph: the example of a child
  that holds commit authority or worktree ownership now names adaptive-dev's implementer role on the `implementer`
  subagent, matching the bundle reference `skill-authoring/references/roles.md` and the role table of
  `CAP-DLV-adaptive-development` (the implementer commits only with its brief's commit authority). The cited test
  `packages/devkit/tests/integration/bundles/authoring/test_bundle.py` asserts the example and the absence of
  `builder`.
- `CAP-DOCS-contract-evidence#workspace-configuration`: the rule now names `packages/devkit-dist/pyproject.toml` and
  `packages/devkit-core/pyproject.toml` as the only configurations declaring the `contract` marker, for
  `just test-dist` and the smoke foundation-only stage respectively, both without devkit-docs. Its cited test
  `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py` asserts exactly that set.
- Left unchanged by reason: `ADR-warning-contract-validation` section 1 and `ADR-contract-marker-plugin` section 6
  state the single devkit-dist declaration as the context and confirmation of their time; neither outcome clause
  governs which configurations declare the marker, and the latter is superseded, so no ADR edit or new ADR is needed.
- Other `builder` mentions in `docs/` are unrelated (a ZIP builder in `ARCH-05-4-distribution-components`) or the
  removal record itself (`ADR-adaptive-kernel-recast`).
- Entrypoints: none written. Both capability changes are wording of a rule and an example; the changed files are a
  bundle reference, a `pyproject.toml` and tests, none a doorway file.

## Source feedback

- `FB-builder-role-example-after-kernel-recast`: resolved. The roles reference, its test and
  `CAP-HARN-agent-guidance` name adaptive-dev's implementer role; verified by `test_bundle.py` (red-01 failing, green-01
  passing) and review-01.
- `FB-smoke-foundation-stage-contract-marker`: resolved. devkit-core declares the marker; the foundation stage now
  collects every test (red-01 exit 2 with four collection errors, green-01 no marker error), and a smoke copy pinning
  the lock's PyYAML passed every stage. The remaining unmodified `just smoke` failure is a different defect, recorded
  as `FB-pyyaml-604-nesting-depth-smoke` (open, not in this unit's scope).

## Deferred work

- `FB-pyyaml-604-nesting-depth-smoke` (open): PyYAML 6.0.4 rejects the 10,000-level nesting that
  `test_libyaml_accepts_deeply_nested_yaml_without_switching_parsers` expects, so `just smoke` exits 1 at the
  foundation stage in a fresh venv. Destination: a later bugfix chosen by the Host.
