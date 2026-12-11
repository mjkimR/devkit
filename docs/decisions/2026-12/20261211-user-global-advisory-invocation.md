---
id: ADR-user-global-advisory-invocation
title: Name the bare devkit form in user-global advisories
summary: "For advisories raised by the user-global installation, which no project environment runs, we name devkit <verb> --global in the bare form instead of uv run devkit, to reach the installation that raised them, accepting a second suggested form limited to global scope."
proposal: SPEC-dist-global-scope
supersedes: [ADR-keep-uv-run-as-the-agent-facing-devkit-invocation]
status: accepted
created_at: 2026-12-11
---

# [ADR-user-global-advisory-invocation] Name the bare devkit form in user-global advisories

## 1. Context & Problem Statement

`ADR-keep-uv-run-as-the-agent-facing-devkit-invocation` makes `uv run devkit` the documented agent-facing form on
every path, so that a suggested command runs the devkit a project's `uv.lock` installs. `ADR-dist-global-scope-root`
adds a user-global installation under the home directory, managed by `devkit sync`, `devkit add`, `devkit remove` and
`devkit status` with `--global`. That installation belongs to the environment that runs `devkit`, usually the user's
global uv tool, and no project environment runs it. `uv run devkit ...` from a project resolves the project's devkit,
which may lack the bundles the global configuration selects; outside a project it either fails or creates an
unrelated environment. An advisory raised at global scope that names `uv run devkit` therefore points the agent at
the wrong installation.

Decided as decision D1 of SPEC-dist-global-scope, which states the advisory form of the `--global` grammar.

## 2. Decision Drivers

- Correctness: a command an advisory suggests reaches the installation that raised the advisory.
- Portability: a global advisory's fix works from any directory, inside or outside a project.
- Structural coherence: project installations keep the one documented form; the exception stays bounded to global
  scope.

## 3. Considered Options

- **Keep `uv run devkit` in every advisory** (current rule): one suggested form; at global scope it reaches a project
  environment, or none, instead of the global installation.
- **Bare `devkit <verb> --global ...` in advisories raised at global scope** (selected): reaches the environment that
  runs `devkit`, as the global installation does; adds a second suggested form limited to that scope.

## 4. Decision Outcome

Chosen: the bare `devkit <verb> --global ...` form for advisories raised at global scope, because it is the only
option that meets the correctness and portability drivers for the user-global installation.

- A devkit command named in an advisory raised at global scope carries `--global` and uses the bare `devkit` form,
  never `uv run devkit`. → `CAP-DIST-global-scope#global-advisory-commands` (MUST)
- Every other devkit invocation an output suggests to an agent keeps the `uv run devkit` form; the user-global
  installation is the one exception. → `CAP-DIST-context-and-playbooks` §1 (MUST)
- An installation step such an advisory names addresses the environment that runs `devkit`, never `uv sync`. →
  `CAP-DIST-global-scope#global-advisory-commands` (MUST)

Supersedes in part `ADR-keep-uv-run-as-the-agent-facing-devkit-invocation`: The documented agent-facing form is `uv run devkit` on every path, for the advisories the user-global installation raises.

The replaced clause continues to hold for every project installation. This decision also amends the two sentences of
`ADR-global-tool-dispatch-invocation` that kept `uv run devkit` for every agent-facing invocation except the
`orchestrate-codex` skill's `devkit codex` calls; they now name the user-global advisory exception as well. The
earlier decision's measurement condition concerns the per-call overhead of `uv run`; this change answers its
correctness and portability drivers, which `uv run devkit` cannot meet for an installation no project environment
runs, so no overhead measurement bears on it.

## 5. Consequences

- Positive: a global advisory's fix runs the installation that raised it from any directory.
- Negative: agents meet two suggested forms, distinguished by `--global`.
- Risk: an activated project environment on `PATH` shadows the global tool for a bare `devkit`; the global
  installation then sees that environment's bundles, and a selected bundle it lacks is refused, never pruned
  (`ADR-dist-global-scope-root`).
- Follow-up: if another installation outside project environments gains advisories, decide its form with that use
  instead of widening this exception by analogy.

## 6. Confirmation

`packages/devkit-dist/tests/integration/features/distribution/test_global_scope.py`
(`test_global_advisories_name_only_global_commands_and_paths`, `test_ownership_conflicts_offer_only_global_fixes`)
asserts that global advisories name `devkit ... --global` and contain no `uv run` or `uv sync`;
`packages/devkit/tests/integration/package/test_agent_output_contract.py` asserts the `uv run devkit` form for
project output.
