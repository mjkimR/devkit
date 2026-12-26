---
id: FB-exec-nested-pytest-projects
title: Temporary pytest projects under devkit exec find the enclosing repository
scope: repo
kind: friction
category: instruction-conflict
target: devkit exec start
origin: agent
severity: workaround
recurring: true
status: promoted
created_at: 2026-12-26
---

# [FB-exec-nested-pytest-projects] Temporary pytest projects under devkit exec find the enclosing repository

## 1. Friction / Question (friction, question)

- **Context** A verification run launched `just test-affected` through `devkit exec start`.
- **Expectation** A fixture that creates a plain directory outside Git finds its own starting directory as the root.
- **Actual** The execution directory placed temporary projects under the repository's `.git` directory.
  In `test_outside_git_without_marker_returns_start`, `find_project_root` returned the enclosing repository.
  The run reported 21 failures.
- **Workaround** The rerun used a fresh temporary directory outside the repository for `TMPDIR`, `TEMP` and
  `TMP`, with a separate external pytest `--basetemp`. All previously failing tests passed at the same revision.
- **Suggestion** Add a short verification note showing how to isolate these temporary paths when tests discover
  project roots. Keep production root discovery unchanged.

## Diagnostic Details

- **Reproduction** Launch `just test-affected --base 8f5f780da --tier all -- -n 6` through `devkit exec start`.
- **Expected / Actual** The fixture expected `start.resolve()` and received the parent repository root.
- **Versions** Both runs used revision `86350c0dd`, Python 3.12.8, uv 0.12.8 and Git 2.56.1.
- **Conditions** The first run placed pytest projects under `<repo>/.git/devkit/executions/<run>/tmp`.
- **Workarounds Attempted** Moving the temporary paths together removed the failures. The runs did not isolate
  which individual setting was sufficient.
- **Related Assets** `FB-leaf-pytest-basetemp-in-scratch-finds-worktree-root` records the same problem under
  worktree scratch. The failing assertion is in `packages/devkit-dist/tests/integration/features/project/test_project.py`
  at line 141.

## Evidence

```text
test_outside_git_without_marker_returns_start
  assert find_project_root(start) == start.resolve()
  actual    <repo>
  expected  <repo>/.git/devkit/executions/<run>/tmp/.../plain/lonely

Temporary paths inside the repository     21 failed, 10938 passed, 24 skipped
Temporary paths outside the repository                10959 passed, 24 skipped
```

- **Disposition**: `SPEC-verification-environment` — Keep root-sensitive fixture directories outside the repository in isolated verification.
