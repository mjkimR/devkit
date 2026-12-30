---
id: FB-graph-batch-seed-help
title: Name the required seed field in graph paths batch help
scope: repo
kind: suggestion
category: other
target: devkit docs graph paths --help
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-30
---

# [FB-graph-batch-seed-help] Name the required seed field in graph paths batch help

## 2. Suggestion / Change Request

The command help leaves out a required input name.

- **Current Procedure**: Read the reference or try a request to learn the object shape for `--batch`.
- **Proposed Procedure**: Show a one-object array with `seed` in the option help.
- **Expected Benefit**: Avoid an invalid request when translating the positional `ID` into a batch.
- **Cost & Risk**: One short example to maintain alongside the parser and existing reference.
- **Attempted**: The request failed with `id`. Retrying with `seed` returned the requested graph paths.

## Diagnostic Details

- **Reproduction**: Run `uv run devkit docs graph paths --help`, then the command below.
- **Expected / Actual**: The option names a JSON array but omits its required object key.
- **Versions**: `113d052900904e5d3a21347a11f420072b6d46fd`.
- **Conditions**: Local Planning lookup for the incoming and outgoing links of capability rules.
- **Workarounds Attempted**: Used the missing key named in the diagnostic.
- **Related Assets**: `docs/reference/development/reference/docs.md:217` already shows the accepted shape.

## Evidence

```text
--batch JSON  One nonempty JSON array of independent requests
uv run devkit docs graph paths --batch '[{"id":"CAP-DIST-essential-bundle#capture-entry","direction":"out","depth":1}]'
(ARGUMENT_INVALID) Invalid --batch: position=1 missing seed
```

## Disposition

Resolved in a session. In `packages/devkit-docs/src/devkit_docs/features/documents/cli/`, `batch.py`
shares the option settings, `graph.py` shows the required `seed` in a one-request array and
`choices.py` keeps its existing help.

`test_paths_batch_help_shows_a_runnable_seed_request` in
`packages/devkit-docs/tests/integration/features/documents/test_graph.py` failed before the change
and passed afterward. The example also ran successfully against this repository.
