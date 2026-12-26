---
id: CAP-DOCS-invariant-models
title: Models of Invariant Documents
summary: "Runs the TLA+ model of an invariant document with a checker the project supplies, compares every configuration with its expected result and records a complete passing run."
area: documents
status: active
usecases: [UC-keep-the-living-spec-consistent]
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/invariant_models/
created_at: 2026-12-26
---

# [CAP-DOCS-invariant-models] Models of Invariant Documents

## 1. Summary

An invariant document about states has a TLA+ model in `<INV ID>/model/` (`ADR-invariant-models`). `devkit docs model
check` runs the model and records that it passed for the present rules. `RULE-invariant-model` then notices a rule that
changed since that run (`CAP-GOV-spec-rules#model-freshness`). A project without models needs neither Java nor a download.

## 2. Scope & Boundary

- **In-Scope**: the manifest, the pin of the checker file, the run of all or selected configurations, the inputs of a
  run and the run record.
- **Out-of-Scope**:
  - Comparison of the record with the rules in a rules run: `CAP-GOV-spec-rules`.
  - Whether a model means what the rules say, and whether a subject needs a model: review, guided by the
    `invariant-writing` instruction (`CAP-DOCS-docs-bundle#invariant-writing`).
  - Other checkers than TLC, and delivery of the checker file (Scope Excluded, `ADR-invariant-models`).

## 3. Business Rules & Policies

1. **Manifest**: A model MUST have a manifest `model.toml`. It lists each `.cfg` file of the directory once with its
   module and expected result, and sorts each rule ID of the document into one of two lists: `model`, the rules that
   the model represents, or `uncovered`. A rule with a `[planned]` marker MAY be missing from both.
2. **Listed rules**: Each listed ID MUST be a rule of the document. The slug of each rule in `model` MUST occur in a
   `.tla` file of the directory. An active rule that a planned rule in `model` replaces MUST be in `uncovered`.
   A planned rule in `model` whose first sentence names what it replaces MUST write exactly `Replaces **<name>**.`,
   with one name.
3. **Model run**: `devkit docs model check <INV ID>` MUST run every configuration of the manifest with the checker TLC
   and compare each result with the expected one.
4. **Expected result**: The expected result MUST be `holds`, `invariant` with the name of the invariant that must be
   violated, or `temporal`. The configuration of a `temporal` entry MUST list exactly one property. IF TLC reports
   another result, another violated invariant or an evaluation or parse error, THEN the entry MUST count as
   unexpected.
5. **Invalid manifest**: IF the manifest is missing, malformed or breaks `CAP-DOCS-invariant-models#manifest`, `CAP-DOCS-invariant-models#listed-rules` or
   `CAP-DOCS-invariant-models#expected-result`, THEN the command MUST start no configuration and exit `2` with `MODEL_MANIFEST_INVALID` naming the entry.
   A document without the subject section counts as an invalid manifest too, because the section is an input of every
   run.
6. **Unexpected result**: IF an entry is unexpected or exceeds its time limit, THEN the command MUST exit `1` with
   `MODEL_RESULT_UNEXPECTED`, name the entry with its expected and actual result, and write no run record.
7. **Project checker**: The command MUST use the checker file that `[tool.docs.models]` of `.devkit/config.toml`
   declares by `path`, `version` and `sha256`. The path is workspace-relative or starts with `~/`, so that several
   worktrees can share one file. The command MUST download nothing, and no devkit wheel contains the checker or
   requires Java.
8. **Invalid pin**: IF the content of `[tool.docs.models]` is missing or malformed, THEN the command and
   `RULE-invariant-model` MUST report `MODEL_CHECKER_UNDECLARED`, the rule only when a document that is not retired
   has a model. Every other reader of `[tool.docs]` checks only that `models` is a table.
9. **Unavailable checker**: IF Java cannot start, or the checker file is missing or its SHA-256 differs, THEN the
   command MUST start no configuration, exit `2` with `MODEL_CHECKER_UNAVAILABLE` naming the missing part and its
   setup, and report no entry as passed or skipped.
10. **Inputs**: The inputs of a run MUST be the rules in the manifest's `model` list, the subject section, the `.tla`
    and `.cfg` files, the manifest's `model` list and configuration entries, and the checker's version and SHA-256.
    The `uncovered` list is no input, so a new rule that no model represents needs a manifest entry and no run. The
    digest of a rule or section ignores line breaks, repeated spaces, the rule's marker, a leading `Replaces
    **<name>**.` sentence and the document part of a reference to another document.
    An untracked file that Git ignores, such as the trace module of a run by hand, is no part of the model.
11. **Run on a copy**: The command MUST copy the model files to a directory outside the workspace, run each TLC
    process there with its own temporary and state directory, and remove the copy before it exits. It MUST write
    nothing but the run record into the workspace.
12. **Run record**: WHEN every entry of the manifest gives its expected result, the command MUST write the run record
    `record.json` with one digest over all inputs together and one digest for each input.
13. **Changed during the run**: IF an input in the workspace differs at the end from the copy that ran, THEN the
    command MUST write no run record and exit `1` with `MODEL_INPUT_CHANGED` naming the input.
    An unexpected result takes precedence: the command then reports `MODEL_RESULT_UNEXPECTED` and names the changed
    inputs in its details.
14. **Selected configurations**: WHERE `--only <configuration>` is given, the command MUST run only those entries and
    write no run record.
15. **Meaning of a record**: Readers MUST treat a run record as evidence that the model passed when the rules had this
    text. It proves neither that model and text say the same nor that the code follows the rules.

A merge of two branches that both ran the model changes the digest over all inputs on both sides. It conflicts, or the
merged record fails the check, until the model has run on the merged text.

## 4. Interfaces & Data Contracts

### 4.1 Command

`devkit docs model check <INV ID> [--only <configuration>]... [--workers N]` with the common options of `devkit docs`.
`<configuration>` is the name of a `.cfg` file. `--workers` is the number of TLC processes at the same time (default:
half the processors, at most 5); they share the processors.

```text
[MODEL_UNEXPECTED: <config> module= expected= actual= seconds=]
[MODEL_CHECK: <INV ID> runs=<n> total=<n> unexpected=<n> seconds= record=<path|->]
```

Text output has one `[MODEL_UNEXPECTED: ...]` line per unexpected entry and one summary line. `--format json` prints
`{"document", "entries": [{"config", "module", "expected", "actual", "passed", "seconds", "detail"}], "total",
"unexpected", "record", "seconds", "error"}` with every entry that ran; `detail` stands only on an error or timeout and
`error` only when the run is no evidence. A result is `holds`, `invariant:<name>`, `temporal`, `error` or `timeout`.
`total` counts the entries of the manifest.

Exit `0`: every entry that ran gave its expected result. Exit `1`: `MODEL_RESULT_UNEXPECTED` or `MODEL_INPUT_CHANGED`.
Exit `2`: no configuration was started, or a process could not start. A signal exits `128 + N` after every process has
stopped and the copy is gone.

### 4.2 Manifest

Authors write `model.toml`:

```toml
[rules]
model = ["INV-order-owner#one-owner"]       # full rule IDs
uncovered = ["INV-order-owner#named-owner"]

[[run]]
config = "WithoutOneOwner.cfg"              # each .cfg file once
module = "Ownership"                        # the .tla file without its suffix
expect = "invariant"                        # holds | invariant | temporal
violates = "OneOwner"                       # only with expect = "invariant"
timeout_seconds = 900                       # optional; 600 by default
```

Both lists are required and may be empty. The files of a model are regular files directly in `model/`. The *subject
section* is the document's H2 `Subject`, with or without a number, up to the next H2.

### 4.3 Pin

```toml
[tool.docs.models]
path = "~/.cache/devkit/tla2tools-1.7.4.jar"
version = "1.7.4"
sha256 = "<64 lower-case hex digits>"
```

### 4.4 Codes

| Code | Level | Condition |
| --- | --- | --- |
| `MODEL_RESULT_UNEXPECTED` | `ERROR` (exit `1`) | An entry gave another result, an error or no result in its time limit. |
| `MODEL_INPUT_CHANGED` | `ERROR` (exit `1`) | An input in the workspace differs at the end from the copy that ran. |
| `MODEL_CHECKER_UNAVAILABLE` | `ERROR` (exit `2`) | Java or the checker file is missing, does not start or has another SHA-256. |
| `MODEL_CHECKER_UNDECLARED` | `ERROR` (exit `2`) | `[tool.docs.models]` is missing or malformed. |
| `MODEL_MANIFEST_INVALID` | `ERROR` (exit `2`) | The manifest is missing, malformed or does not fit the document or the files. |
| `ARGUMENT_INVALID` | `ERROR` (exit `2`) | Unknown `--only`, `--workers` below 1, an ID of another kind, a document without a model, or a temporary directory inside the workspace. |

`DESIGN-invariant-model-record` holds the fields and digests of `record.json`.
