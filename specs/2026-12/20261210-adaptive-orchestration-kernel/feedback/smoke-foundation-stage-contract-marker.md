---
id: FB-smoke-foundation-stage-contract-marker
title: just smoke fails at the foundation-only stage on the unregistered contract marker
scope: repo
kind: friction
category: tool-error
target: tests/e2e/smoke.sh
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-smoke-foundation-stage-contract-marker] just smoke fails at the foundation-only stage on the unregistered contract marker

## 1. Friction / Question (friction, question)

- **Context**: Running the T-11 exit check `just smoke` for `SPEC-adaptive-orchestration-kernel`.
- **Expectation**: The smoke script passes its foundation-only consumer stage and reaches later stages.
- **Actual**: The stage runs `pytest -c packages/devkit-core/pyproject.toml` with `--strict-markers` in a venv holding
  only the core and advisory wheels; four devkit-core test files use `@pytest.mark.contract`, which only
  `packages/devkit-dist/pyproject.toml` registers, so collection errors with `'contract' not found in markers`.
- **Workaround (or Interpretation Chosen)**: The changed smoke line was probed separately; the failure is recorded
  as pre-existing because `packages/devkit-core` and `packages/devkit-advisory` are unchanged from `main`.
- **Suggestion**: Register the `contract` marker in `packages/devkit-core/pyproject.toml` (or the foundation stage's
  pytest invocation).

## Diagnostic Details

- **Reproduction**: `just smoke` in a worktree of the branch.
- **Expected / Actual**: Expected pass; observed exit 2 at the foundation-only consumer stage.
- **Versions**: unknown beyond the branch head.
- **Conditions**: Workspace venv runs pass (the marker is registered there); only the isolated foundation venv fails.
- **Workarounds Attempted**: none in scope.
- **Related Assets**: `packages/devkit-core/tests/unit/base/test_errors.py`, `packages/devkit-dist/pyproject.toml`.

## Evidence

```text
ERROR ... 'contract' not found in `markers` configuration option (4 devkit-core test files)
```

## Disposition

- **Disposition**: Resolved directly by `SPEC-adaptive-kernel-followups`. `packages/devkit-core/pyproject.toml`
  declares the `contract` marker, and `CAP-DOCS-contract-evidence#workspace-configuration` and its configuration test
  name devkit-core beside devkit-dist. The foundation-only stage now collects every devkit-core test. Its one remaining
  failure under PyYAML 6.0.4 is a separate defect, recorded as `FB-pyyaml-604-nesting-depth-smoke`.
- **Verification**: the foundation stage from built wheels exits 2 with four marker collection errors before the
  change and collects without them after (`envelopes/red-01.yaml`, `envelopes/green-01.yaml` of that spec); a smoke
  copy pinning PyYAML 6.0.3 passed every stage.
