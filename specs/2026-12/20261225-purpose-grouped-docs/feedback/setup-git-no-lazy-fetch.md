---
id: FB-setup-git-no-lazy-fetch
title: Document the Git option required by history readers
scope: repo
kind: friction
category: docs-mismatch
target: docs/reference/development/setup.md
origin: agent
severity: workaround
recurring: false
status: promoted
created_at: 2026-12-25
---

# [FB-setup-git-no-lazy-fetch] Document the Git option required by history readers

## 1. Friction

- **Context**. A full affected test run exercised repository history readers.
- **Expectation**. The setup guide lists Git without a version or feature requirement.
- **Actual**. Git 2.43.0 rejected `--no-lazy-fetch`. The history readers raised `GitError`.
- **Workaround**. Put Git 2.56.1 on the test process search path, including for isolated homes.
- **Suggestion**. Add a feature check to the prerequisites so contributors can identify an
  incompatible Git before running the full test suite.

## Diagnostic Details

- **Reproduction**. In a checkout with a commit, run `git --no-lazy-fetch rev-parse HEAD`.
- **Expected / Actual**. The command should print a commit ID. It rejected the option on Git 2.43.0.
- **Versions**. Git 2.43.0 and 2.56.1 on Linux.
- **Conditions**. A full run of `just test-affected --tier all` included tests in isolated environments.
- **Workarounds Attempted**. The same command printed the commit ID on Git 2.56.1.
- **Related Assets**. The prerequisites in `docs/reference/development/setup.md` and the call in
  `packages/devkit-docs/src/devkit_docs/features/documents/repositories/workspace.py` use different
  assumptions about the available Git options.

## Evidence

```text
Git 2.43.0 returned "unknown option: --no-lazy-fetch".
The earlier full run had 122 failures, 10,727 passes and 24 skips.
Several traces reported GitError for --no-lazy-fetch.
Git 2.56.1 accepted the option in the same checkout.
```

- **Disposition**: `SPEC-verification-environment` — Document a feature probe for the Git used by the test process.
