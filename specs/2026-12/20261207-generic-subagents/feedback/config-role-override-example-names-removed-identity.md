---
id: FB-config-role-override-example-names-removed-identity
title: "The config template help names the removed spec:scout subagent as its role override example"
scope: repo
kind: friction
category: docs-mismatch
target: packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config.py
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-config-role-override-example-names-removed-identity] The config template help names the removed spec:scout subagent as its role override example

## 1. Friction / Question (friction, question)

- **Context**: `SPEC-generic-subagents` moved `scout` from the `spec` bundle to the `docs` bundle, so the subagent
  identity is now `docs:scout`.
- **Expectation**: Every shipped `[subagents.roles]` example names an identity that sync accepts.
- **Actual**: The `devkit config` template help still reads `{"spec:scout" = {level = "compact"}}`. Copying it into
  `.devkit/config.toml` makes `devkit sync` fail with a `ConfigError` for `subagents.roles.spec:scout`. The
  capability example in `CAP-DIST-sync-and-transactions` was corrected in this unit; the source file is outside the
  unit's write scope.
- **Workaround (or Interpretation Chosen)**: Left the source unchanged and reported it to the Host.
- **Suggestion**: Change the help text to `{"docs:scout" = {level = "compact"}}` in a follow-up that owns devkit-dist
  configuration.

## Evidence

```text
config.py:687 'Bundle-qualified role overrides: {"spec:scout" = {level = "compact"}}; common contracts only'
review-01 probe: ConfigError subagents.roles.spec:scout (services/subagents.py:161)
```

## Disposition

Resolved in session branch `dev-removed-identity-docs`: `config.py` help now shows `{"docs:scout" = {level = "compact"}}`;
`test_config_help_role_override_example_names_a_shipped_generic_subagent` in
`packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py` failed before the change and passes
after it.
