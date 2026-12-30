---
sources:
  ARCH-08-1-agent-output: 35a38a8e1b109cc0767ef01b1f5c0f1af72f7af3
  CAP-ADV-agent-advisory-protocol: 75a35cb5d91962b4b596ef94e91d194a924af6ef
  CAP-CMP-bounded-execution: a44c266ece52aacf0205ca8afbe6308f6a7ff2dd
title: Compact command output
---

# Compact command output

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use `devkit run` when a test or build produces more output than the agent can read. The runner keeps a full log and sends a compact view of the result. For background, see [Concepts](../concepts.md).

## Run a command through it

```sh
devkit run -- just test
devkit run -- uv run pytest tests/unit/test_scan.py -k timeout
devkit run --format json -- npm run lint
```

Options go before the command; everything from the command on is passed through unchanged. The command runs in the
current directory with stdin closed, so a command waiting for input ends instead of hanging the agent. To run
several commands, wrap a recipe that chains them (`devkit run -- just lint`); the runner wraps, it does not plan.

## Read the result

```text
[RUN: "just test" outcome=failed exit=1 log=/tmp/devkit-run-501/<project>/20261026-101500-just-ab12.log]
[RUN_SUMMARY: "3 failed, 412 passed in 21.4s"]
[RUN_FAILURE: "tests/unit/test_x.py::test_y" kind=failed message=-]
[RUN_WARNING: "DeprecationWarning: ..." location=tests/test_x.py:12]
[RUN_OMITTED: summaries=0 failures=0 warnings=2 advisories=0 output=0]
[RUN_OUTPUT: shown=8000 omitted=31250 filtered=840]
<excerpt>
```

- `[RUN]` gives the outcome, the command's own exit code and the log path.
- `[RUN_SUMMARY]` lines are the result lines the tool printed (pytest, ruff, mypy, Pyright, tsc, Jest, Vitest,
  Playwright, cargo, ESLint, Prettier, coverage totals and `devkit rules` summaries are recognized). A command that
  passed without a recognized summary shows its last lines instead (`[RUN_LAST_LINE]`).
- On failure only, `[RUN_FAILURE]` names failed pytest tests the excerpt cut out, so you can rerun them by node ID,
  and the excerpt shows the head and tail of the output with progress and noise filtered.
- `[RUN_OMITTED]` counts whatever did not fit; nothing is dropped silently. Every omission marker in the excerpt
  names the log lines it stands for, so `sed -n 'A,Bp' <log>` shows exactly what was left out.

Advisory blocks printed by nested `devkit` commands are lifted out whole and relayed on stderr, errors last, so the
decisive `[ACTION]` survives even when the surrounding output is cut ([Advisories](advisory.md)).

## Exit codes

The runner exits `0` on success or `1` on failure. The child command’s own code appears in `exit=`. Under `--strict` a relayed `[WARN]` can turn success into exit `1`. Exit `2` means the runner could not start the command, write the log or parse its arguments.

Interrupt an active run with Ctrl-C and the runner stops the process group. It gives remaining processes up to five seconds to exit. The `[RUN]` line shows `outcome=interrupted` and the log path. The runner exits with `128 + N` for signal `N`. Once the runner has reaped the command, it leaves any background processes alone.

## Logs

Logs live outside the work tree, under a per-user, per-project directory in the system temporary directory (created
`0700`). Each run writes one file and the 20 newest per project are kept. The log is the full record: read it with
`rg` or `sed` when the view is not enough.

## Make the view smaller

The largest remaining part of a failure is usually the tool's own report, which only the tool can shorten
reliably. In your recipes, use `pytest --tb=short` and `ruff check --output-format=concise`; the `devkit-run`
instruction recommends both. A command that runs longer than `--slow-after` seconds (default `60`, `0` turns it off)
adds a `RUN_SLOW_COMMAND` notice suggesting a narrower run.

## Where agents learn it

`devkit run` ships with `devkit-agt`; the auto-selected `harness` bundle's `devkit-run` instruction teaches agents to
use it and to put it inside your verification recipes. If your agents often run narrowed commands outside the
recipes, select the opt-in preset with `devkit add harness:run`, which adds one short `AGENTS.md` line pointing at
the runner.

Gates and workflow checks reuse the same runner: the `verify-commands` commit gate runs every command through it
and puts only the bounded view in its refusal ([Commit gates](gate.md)), and `devkit generated` reports a failed
regeneration command the same way ([Generated Files](generated.md)). Library callers use
`devkit_agt.features.compact.run_command`, which never prints and returns a `CommandRun`; its `failure_details` are
the advisory detail lines both of those reuse.

## Sources

- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-08-1-agent-output.md)
- [CAP-ADV-agent-advisory-protocol](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md)
- [CAP-CMP-bounded-execution](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/compact/CAP-CMP-bounded-execution.md)
- [Compact reference](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/reference/development/reference/compact.md)
