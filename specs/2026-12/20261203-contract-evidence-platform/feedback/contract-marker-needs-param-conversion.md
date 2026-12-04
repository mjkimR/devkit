---
id: FB-contract-marker-needs-param-conversion
title: A rule verified by one case of a plain-value parametrize cannot be tagged without converting the case to pytest.param
scope: repo
kind: question
category: spec-ambiguity
target: CAP-DOCS-contract-evidence
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-03
---

# [FB-contract-marker-needs-param-conversion] A rule verified by one case of a plain-value parametrize cannot be tagged without converting the case to pytest.param

## 1. Friction / Question (friction, question)

- **Context**: The contract evidence backfill allows only marker additions: a decorator, a `pytestmark` entry or a
  `marks=` on an existing `pytest.param`; no parametrization change.
- **Expectation**: Every rule with an existing verifying test can be tagged.
- **Actual**: Four rules are verified by a single case of a parametrize whose values are plain strings or tuples. A
  function-wide marker would also cover cases that do not verify the rule (criterion 3), and a per-case mark needs the
  value rewrapped as `pytest.param(..., marks=...)`, which keeps the case and its ID but rewrites the parametrize line.
- **Workaround (or Interpretation Chosen)**: The cases were left untagged. Three rules stay unverified:
  `CAP-DLV-deep-research#explicit-invocation`, `CAP-DLV-release-handbook#wording` and
  `CAP-DIST-in-repo-bundles#snapshot-source`; `CAP-HARN-command-mount#stdout-is-the-result` is covered by other tests.
- **Suggestion**: Decide whether wrapping a plain parametrize value in `pytest.param` with an unchanged ID counts as a
  marker-only change for backfills, and state it in `CAP-DOCS-contract-evidence` marker forms.

## Evidence

```text
packages/devkit-catalog/tests/integration/bundles/test_deep_research.py: test_entry_projects_explicit_invocation_for_each_host parametrized over plain strings; only the deep-research case verifies the rule
tools/devkit-dev/tests/integration/test_handbook_script.py: test_verification_rejects_an_inaccurate_page parametrized over tuples; one case verifies release-handbook wording
packages/devkit-dist/tests/integration/features/distribution: test_unsupported_provider_metadata_and_declarative_references; only the initializer case checks that provider code is not executed
packages/devkit tests: read-only command parametrize mixes mount and non-mount commands
```

## Resolution

- **Disposition**: Session fix (4578975e3): the single verifying case of each of the three tests is a `pytest.param` with a `contract` mark; `devkit docs evidence` reports each rule counted=1, status=implemented, with node IDs unchanged.
