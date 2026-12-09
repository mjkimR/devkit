---
id: FB-docs-drift-sweep-follow-up-drift
title: Two documentation drifts found in review lie outside the docs-drift sweep's audited findings
scope: repo
kind: friction
category: docs-mismatch
target: CAP-HARN-command-mount, ARCH-07-deployment
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-docs-drift-sweep-follow-up-drift] Two documentation drifts found in review lie outside the docs-drift sweep's audited findings

## 1. Friction / Question (friction, question)

- **Context**: The review of `SPEC-docs-drift-sweep` checked each audited fix against the code and found two
  neighboring statements that also disagree with it.
- **Expectation**: The exit-code table of `CAP-HARN-command-mount` §4.7 and the release order in
  `ARCH-07-deployment` state the current command behavior.
- **Actual**: The exit-1 row of `CAP-HARN-command-mount` §4.7 omits the composed `<KIND>_STOPPED` result: a composed
  `accept-plan` or `handoff --effort` that stops after partial effects exits `1`, while the exit-2 row's "other
  `SPEC_*` errors" implies `2`. `ARCH-07-deployment` still tells the reader to rerun `just version-sync` without the
  required `--baseline FILE`, which refuses with `RELEASE_BASELINE_REQUIRED`.
- **Workaround (or Interpretation Chosen)**: Left unchanged: neither is an audited finding, and `ARCH-07-deployment`
  is outside the sweep's architecture write grant. The ci-cd and README copies of the version-sync sentence were fixed.
- **Suggestion**: Add the `<KIND>_STOPPED` case to the exit-1 row and `--baseline FILE` to the `ARCH-07-deployment`
  rerun sentence in a later documentation change.

## Diagnostic Details

- **Reproduction**: Read `docs/capabilities/harness/CAP-HARN-command-mount.md` §4.7 and
  `docs/architecture/ARCH-07-deployment.md` near the version-sync rerun sentence; compare with the code below.
- **Expected / Actual**: Expected the documented exit codes and command form; actual as stated above.
- **Versions**: devkit worktree at the `SPEC-docs-drift-sweep` review head.
- **Conditions**: not applicable.
- **Workarounds Attempted**: not attempted.
- **Related Assets**: `packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py` (`_composed_exit`),
  `scripts/releases/cli.py` (baseline requirement), `CAP-HARN-command-mount`, `ARCH-07-deployment`.

## Evidence

```text
proposals.py _composed_exit: return 1 if effects else 2
scripts/releases/cli.py:74-79: version-sync and version-check require --baseline FILE
ARCH-07-deployment: "resolve its advisory and rerun `just version-sync`"
```

## Disposition

Resolved directly on main: the exit-1 row of `CAP-HARN-command-mount` §4.7 now names a composed `proposal
accept-plan` or `proposal handoff --effort` that stopped after partial effects (`_composed_exit` returns `1`), and
`ARCH-07-deployment` reruns `just version-sync --baseline FILE`.
