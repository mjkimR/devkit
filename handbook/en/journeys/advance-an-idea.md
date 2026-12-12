---
sources:
  CAP-DIST-sync-and-transactions: 0f26deb3c972f9bddc14010a57802de609cabecd
  CAP-DLV-adaptive-development: c81fc2fb2004d06f5dc49a01d19160711973f49a
  CAP-DLV-adaptive-kernel: e83e87b0e570268a1c6007fb02e8b15c98e1dfe1
  CAP-HARN-agent-guidance: a691bcf13b2ce7cfaa4c12d6632ecc28cd566ce5
  UC-advance-an-idea: c3ddab653ddafcb2c742ba2eda4b85438dead4af
title: Advance an idea
---

# Advance an idea

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use `/adaptive-dev` to answer a product question, try a bounded change or verify a representative task.
For example, ask the agent to check whether a first-time visitor can save a draft and find it after reopening the app.
Adaptive development can remain the project's development approach for the life of the product.

## Before you start

Install `devkit-adaptive` and select the bundle with `uv run devkit add adaptive-dev`.
Set the project's choice in `.devkit/config.toml`.

```toml
[development]
approach = "adaptive-dev"
```

Check `configuration.development.approach` in `uv run devkit config show`. Selecting the bundle leaves the default
`sdd` in place. If the setting is invalid or still says `sdd`, the agent stops before product work.

## Choose one action

1. Tell the Host what you want to learn or resume. It checks the implementation, run instructions and
   `.devkit/adaptive-dev.md`. It resolves project extensions with `uv run devkit adaptive extensions show`,
   reads the required documents and follows the routes that apply.
2. If the context looks stale, the Host runs `uv run devkit adaptive context check` and
   `uv run devkit adaptive boundary list`. An outstanding boundary signals interrupted work.
   The Host checks current files before relying on a recorded result.
3. The Host asks for a product decision only when it changes the next action. It then runs the agreed experiment,
   implements the change or checks the representative flow. Missing evidence stays unverified.

## Check the work

The Host can use a planner, clarifier, implementer, reviewer or documenter. Each role reports to the Host.
Concurrent writers work in separate worktrees. The Host records each delegation with a boundary snapshot,
then checks the returned changes and runs the task tier for each writing task. An out-of-scope change
requires investigation before the Host can accept the result.

Before landing, the Host runs the batch tier on the combined result, including full verification, review and
document checks. `uv run devkit adaptive plan --tier batch --base <commit>` lists the checks, document targets
and uncovered paths. The Host runs the checks separately. See [Extend adaptive development](extend-adaptive-development.md)
for project-specific checks and roles.

## Resume later

Only the Host updates the adaptive-dev current context in `.devkit/adaptive-dev.md`.
The `Source:` line identifies the last work commit it describes. Use `Documents` to find the relevant records
or see which items remain `undocumented`. After an interruption, start with `In flight` for the failed checks,
active assignments and recovery action. The file also records the goal, decisions, verification and next useful action.

[Adopting SDD](adopt-sdd-from-adaptive-development.md) requires your explicit choice.

## Sources

- [UC-advance-an-idea](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/delivery/UC-advance-an-idea.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
