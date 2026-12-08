---
id: PLAN-test-sweep
spec: SPEC-test-sweep
---

# Technical Plan: `SPEC-test-sweep` Test suite cleanup from the code-sweep tests audit

## 1. Constitution & Invariant Review

None. The change is test code, test support, pytest `pythonpath` entries and one call-time default in
`scripts/releases/prepare.py`. It changes no capability rule, ADR or architecture constraint: the test tiers and
support locations follow `ARCH-05-2-components` (tests mirror source ownership, helpers in `tests/support/`, a rule's
tests in `<rule>/tests/`). Moving a test that carries a `pytest.mark.contract` marker keeps the marker; a capability
whose evidence citation names the moved file is updated as a recorded scope extension.

Evidence narrowing, bounded: decision 4 keeps one adaptive formal lifecycle parameter, so the adaptive-dev evidence of
`CAP-DLV-adaptive-development` now runs the DESIGN role at the `docs` root only. The DOMAIN and OPS roles and the
namespace root keep their evidence through the same `docs_support.formal_lifecycle` harness in the spec suite, whose
role and root handling does not depend on the approach; the capability's rules and markers are unchanged.

## 2. Architecture Overview & Impact

- Target area: the test trees of every package, `tools/devkit-dev`, the rule test folders, the viewer frontend
  tests and the test support trees.
- New support modules (one owner each):
  - `packages/devkit-core/tests/support/coresupport/git.py` (X1): `git(repo, *args)` with a `GIT_*`-free environment
    and the fixture `isolated_git` that strips `GIT_*` and sets `GIT_CEILING_DIRECTORIES` to the test's temporary
    root. A tree activates it by importing it in its root `conftest.py`; the core conftest and the two identical dist
    conftests become imports of it.
  - `packages/devkit-dist/tests/support/distsupport/bundle_text.py` (X8): the reader factory both `bundle_text`
    copies become; the old modules stay as thin bindings so consumers migrate in later waves.
  - `packages/devkit-dist/tests/support/distsupport/wheels.py` (X5): a content-addressed wheel cache shared across
    xdist workers (key: relative paths, file bytes and mode bits of the built project; writes renamed into place).
  - `packages/devkit/tests/support/testsupport/releases.py` (F2.3) and `testsupport/integration.py` (X2).
  - `packages/devkit-docs/tests/support/docs_support/formal_lifecycle.py` (X3): one `Exercise` harness parametrized
    by approach.
  - `packages/devkit-spec/tests/support/spec_support/delivery.py` (X4): session-scoped `synced_template` and
    `committed_synced_template`.
- Product change: `scripts/releases/prepare.py` resolves the default builder when called, not at definition time
  (F2.2), so a test can supply the cached builder; behavior is otherwise unchanged.
- Pytest configuration: `pythonpath` gains `packages/devkit-core/tests/support` (root and every package section that
  runs X1 consumers) and the support paths X3 needs for devkit-adaptive. No dependency or `uv.lock` change.
- Declared-scope note (Host authority): the root `[tool.pyright] extraPaths` gains
  `./packages/devkit-core/tests/support` inside T-01's declared `pyproject.toml` scope, so `just check` resolves
  `coresupport` the same way the pytest `pythonpath` does.

## 3. Component & Interface Design

```python
# coresupport/git.py
def git(repo: Path, *args: str) -> str: ...                    # GIT_* stripped, check=True, returns stdout
@pytest.fixture
def isolated_git(monkeypatch, tmp_path_factory) -> None: ...  # delenv GIT_*; set GIT_CEILING_DIRECTORIES

# distsupport/wheels.py
def build_wheel(project: Path, out_dir: Path, *, builder: Callable[..., Path] | None = None) -> Path: ...
```

The poll helper (X11b) for `isolated_execution/test_lifecycle.py` waits on a gate file or the leader's exit; its
timeout bounds a hung test and is never a wait the test needs.

## 4. Error Handling & Edge Cases

- A strengthened assertion that fails on the product exposes a defect: a small fix lands in the owning product file
  as a recorded scope extension; anything larger is recorded as feedback and listed in the final report.
- Shared templates are read-only: every test that writes copies the template into `tmp_path` first (F4.1 precedes
  X4; F5.4 first checks that no synced file stores the absolute workspace path).
- The wheel cache tolerates concurrent workers: a writer builds into a temporary path and renames it into place.

## 5. Verification & Test Plan

- Between waves: each task's `_Exit-Check:` commands, `just lint-check`, `just check`, the affected unit and
  integration tests (`just test-affected --base <wave start> --tier unit-integration`) and the e2e files the wave
  added or changed.
- Flake fixes (AC-03): a 20-iteration loop over each touched node ID with `uv run --frozen pytest <node>`; pass
  counts recorded.
- Final wave (AC-08): `just lint-check`, `just check`, `uv run --frozen devkit sync --check`,
  `uv run --frozen devkit generated check`, `uv run --frozen devkit rules check`,
  `uv run --frozen devkit rules check --ci --base 144d24b6a`, `just viewer test`, `just test all --durations=15`,
  `just test-dist`, `just rules-test`, `just test-e2e`.
- Baseline: the head `144d24b6a` measured before any edit with `just test all --durations=15` (wall time, counts and
  the 15 slowest tests), compared with the final run in `materials/measurements.md`.
