---
id: FB-e2e-wheel-lists-miss-new-pins
title: Installed-consumer e2e tests hard-code their wheel lists and break on a new pinned dependency
scope: repo
kind: suggestion
category: other
target: packages/*/tests/e2e/bundles/*/test_installed_consumer.py
origin: agent
severity: workaround
recurring: false
status: open
created_at: 2026-12-11
---

# [FB-e2e-wheel-lists-miss-new-pins] Installed-consumer e2e tests hard-code their wheel lists and break on a new pinned dependency

Test maintenance: each installed-consumer test lists the workspace packages to build by hand.

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: Each catalog, adaptive and docs installed-consumer test names the packages whose wheels it
  builds. When `SPEC-essential-package` made devkit-catalog and devkit-docs pin devkit-essential, five of these tests
  failed at `uv pip install` (resolution error) until devkit-essential was added to each list by hand; the
  `just test-affected` full run did not include them.
- **Proposed Procedure**: Let `distsupport.wheels.workspace_wheels` (or a helper beside it) add the workspace
  dependency closure of the named packages from their `pyproject.toml` requirements, so a test names only the
  packages under test.
- **Expected Benefit**: A new pinned workspace dependency needs no edit across e2e files and cannot surface late.
- **Cost & Risk**: Tests that assert a package is absent must keep it out of the closure explicitly.
- **Attempted**: Hypothesis; observed the five failures and the manual fix in this spec.

## Evidence

```text
devkit-catalog==0.1.6 depends on devkit-essential==0.1.7 ... devkit-essential was not found in the package registry
(4 catalog installed-consumer tests failed, 2 adaptive errors) before the package lists were extended.
```
