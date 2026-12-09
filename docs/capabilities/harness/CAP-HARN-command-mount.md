---
id: CAP-HARN-command-mount
title: devkit spec and devkit docs Command Mounts and Output Conventions
summary: "How the devkit spec and devkit docs command groups mount into devkit's command line through devkit.commands entry points, their --version lines, and the output conventions all their subcommands share (options, sentinel encoding, [PAGE] and [NEXT_CMD] paging, JSON, advisories, exit codes)."
area: harness
status: active
created_at: 2026-10-13
usecases:
  - UC-adopt-in-an-existing-repository
entrypoints:
  - packages/devkit-spec/src/devkit_spec/cli.py
  - packages/devkit-spec/src/devkit_spec/adapters/cli.py
  - packages/devkit-docs/src/devkit_docs/cli.py
  - packages/devkit-docs/src/devkit_docs/adapters/cli.py
---

# [CAP-HARN-command-mount] devkit spec and devkit docs Command Mounts and Output Conventions

## 1. Summary

devkit-spec and devkit-docs have no executable of their own. devkit-spec's click group `spec` (`devkit_spec.cli:cli`)
is registered under the `devkit.commands` entry point `spec`, and devkit-docs' group `docs` (`devkit_docs.cli:cli`)
under the entry point `docs` (`ADR-document-system`); devkit's root group imports each only when its command runs
(`ARCH-05-3-command-plugins`). Agents reach
the whole toolchain through the one `devkit` executable of the project environment. Every subcommand is built on
`devkit_dist.adapters.cli` and follows devkit's agent-first output contract
(`ARCH-08-1-agent-output`). Rationale:
`ADR-document-system`.

## 2. Scope & Boundary

- **In-Scope**: the entry points of both packages, the `devkit spec` and `devkit docs` groups and their `--version`
  options, the subcommand catalog, and the conventions shared by all subcommands: options, sentinel encoding, paging,
  JSON, advisories, exit codes and the `SPEC_` and `DOCS_` code namespaces.
- **Out-of-Scope**: each subcommand's own contract (see the catalog in 4.2); devkit's root command line, plugin
  loading and the Agent Advisory Protocol renderer.
- **Non-Goals**:
  - **Scope Excluded**: a separate `devkit-spec` or `devkit-docs` console script. `devkit --version` reports devkit
    itself; the package versions are `devkit spec --version` and `devkit docs --version`.
  - **Scope Excluded**: terminal-dependent output (colour, tables, progress) on stdout.

## 3. Business Rules & Policies

1. **stdout is the result**: a command MUST print one-line `[KIND: ...]` sentinels, or exactly one JSON object under
   `--format json`; stderr carries Agent Advisory Protocol blocks (`[ERROR]`, `[WARN]`, `[NOTICE]`) and `[INFO]` log
   lines only under `-v`.
2. **Errors are advisories**: a failure or refusal MUST be raised as an `AdvisoryError` subclass of
   `devkit_spec.base.errors.SpecError` (`devkit spec`) or `devkit_docs.base.errors.DocsError` (`devkit docs`, and the
   document model a `devkit spec` command reads) with a stable `SPEC_`- or `DOCS_`-prefixed code and a deterministic
   `[ACTION]`; agents branch on
   codes, never on message text. devkit's own codes (`ARGUMENT_INVALID`, `GIT_FAILED`, `CONFIG_INVALID`, ...) pass
   through unchanged.
3. **Warnings and notices are results**: something a successful operation must report is returned under `notices`
   at `WARNING` or `NOTICE` and printed after the result; it never changes the exit code except under `--strict`.
4. **Libraries never print**: commands write only through `devkit_dist.adapters.cli` (`boundary`, `echo_json`,
   `echo_notices`, `exit_on_warnings`, `sentinel`, `fields_line`, `echo_page`).
5. **Every code is documented**: each `code` a `SpecError` or `DocsError` subclass declares MUST appear as
   `` `CODE` `` in a document under `docs/` (`packages/devkit-spec/tests/integration/package/test_documented_codes.py`,
   `packages/devkit-docs/tests/integration/package/test_documented_codes.py`).
6. **Public surface only**: the CLI uses devkit through its public modules (`devkit_dist.adapters.cli`, `devkit_agt.features.workflow`,
   `devkit_agt.features.worktree`, `devkit.advisory`, ...), never private helpers.

## 4. Interfaces & Data Contracts

### 4.1 Entry Points

```toml
# packages/devkit-spec/pyproject.toml
[project.entry-points."devkit.bundles"]
spec = "devkit_spec"                 # the spec bundle, deployed by devkit sync (auto_select)

[project.entry-points."devkit.commands"]
spec = "devkit_spec.cli:cli"         # the command group mounted as `devkit spec`

# packages/devkit-docs/pyproject.toml
[project.entry-points."devkit.commands"]
docs = "devkit_docs.cli:cli"         # the command group mounted as `devkit docs`
```

`devkit spec --version` prints `[VERSION: devkit-spec <version>]` and `devkit docs --version` prints
`[VERSION: devkit-docs <version>]` (the installed distribution's version); each exits `0` and is eager, so it works
without a subcommand.

### 4.2 Subcommand Catalog

| Command | Capability |
| --- | --- |
| `devkit docs resolve`, `refs`, `list`, `supersession` | `CAP-DOCS-document-lookup` |
| `devkit docs search` | `CAP-DOCS-document-search` |
| `devkit docs evidence`, `show` | `CAP-DOCS-contract-evidence` |
| `devkit spec entrypoints` | `CAP-TRACE-code-entrypoints` |
| `devkit spec new`, `devkit spec wave check` | `CAP-DLV-spec-bundles` |
| `devkit spec proposal new\|padr\|check` | `CAP-DLV-proposal-authoring` |
| `devkit spec proposal accept\|accept-plan\|report` | `CAP-DLV-proposal-acceptance` |
| `devkit spec proposal handoff\|prune\|settle-conflicts` | `CAP-DLV-proposal-handoff` |
| `devkit spec worker inspect` | `CAP-DLV-delivery-roles` |
| `devkit spec policy` | `CAP-DLV-project-policy` |
| `devkit spec scope collect\|release\|sweep` | `CAP-COLL-work-scope-registry` |

### 4.3 Shared Options

Every subcommand (through `workspace_option`, `FORMAT_OPTION` and `boundary`):

| Option | Meaning |
| --- | --- |
| `-w/--workspace-root DIR` | Workspace root (default: the devkit project containing the current directory). Paths in output are relative to it. |
| `--format text\|json` | Sentinel lines (default) or one JSON object. |
| `-q/--quiet` | Hide `[NOTICE]` blocks on stderr (or `DEVKIT_QUIET=1`). |
| `-v/--verbose` | Also print `[INFO]` log lines on stderr (or `DEVKIT_VERBOSE=1`). |
| `--strict` | Exit `1` when a warning was reported (or `DEVKIT_STRICT=1`). |

From a subdirectory, `devkit spec wave check --unit specs/example -w /work/project --format json` reads
`/work/project/specs/example/tasks.md`. Its success object contains only `status`; its failure object contains
only `error`. `CAP-DLV-spec-bundles` owns the task grammar and the full output contract.

### 4.4 Sentinel Encoding

A sentinel is `[KIND: <positional> key=value ...]`, or `[KIND: key=value ...]` without a positional value. A value
is printed as:

- `-` when it is empty or absent (`None`, `""`);
- `yes` / `no` for a boolean;
- bare when it has no whitespace, `"`, `[`, `]`, `=` or backslash;
- otherwise a JSON string (`setup="uv sync"`), non-ASCII kept.

### 4.5 Paging

The listing commands `list` and `refs` take `--limit/-n` (default `20`, `0` for all) and `--offset` (default `0`)
and end their items with the shared `[PAGE: ...]` and `[NEXT_CMD: ...]` lines of `ARCH-08-1-agent-output` section 3:

```text
[PAGE: total=57 offset=0 limit=20 count=20 next=20 hidden=0]
[NEXT_CMD: uv run devkit docs list capability --limit 20 --offset 20]
```

On `list`, `[PAGE: ...]` adds `hidden`, the count of historical documents the selection left out, and a last
`[HISTORY_CMD: ...]` line repeating the command with `--history` follows when it is above `0`
(`CAP-DOCS-document-lookup`); `refs` prints no `hidden`. A negative `--limit` or `--offset` is
`ARGUMENT_INVALID`. `[NEXT_CMD: uv run devkit workflow next --unit <dir>]` is also the line `devkit spec new`,
`proposal new` and `proposal handoff` print when the unit they created is bound to a workflow.

### 4.6 JSON and Errors

Under `--format json` stdout carries exactly one object: the command's result with its `notices` (each
`notice.to_dict()`), or, when the command fails, `{"error": {...}}` with the warnings and notices reported before it
under `notices`. A command that reports a result and errors together (`resolve` with unresolved IDs,
`scope sweep`) puts the errors under `errors` in its result object instead. In text mode the error block goes to stderr.

### 4.7 Exit Codes

| Code | Meaning |
| --- | --- |
| `0` | Success, including results that carry warnings or notices. |
| `1` | A warning under `--strict`, or a negative result: wave validation (`SPEC_WAVE_GRAPH_INVALID`, `SPEC_WAVE_PATH_ESCAPE`, `SPEC_WAVE_RESERVED_OUTPUT`, `SPEC_WAVE_OVERLAP`), `worker inspect` (`SPEC_WORKER_CHECK_FAILED`), `proposal accept --check` (not eligible), `proposal settle-conflicts` (`SPEC_CONFLICTS_REMAIN`) `proposal check` (`SPEC_PROPOSAL_IN_PLANNING`), and a composed `proposal accept-plan` or `proposal handoff --effort` that stopped after partial effects. |
| `2` | The command could not run or refused: other `SPEC_*` errors (including `SPEC_WAVE_UNIT_UNREADABLE`), `DOCS_*` errors, devkit's `ARGUMENT_INVALID`, and any unexpected exception (`UNEXPECTED_ERROR`, traceback under `-v`). A closed stdout (`BrokenPipeError`) exits `2` without output. |
