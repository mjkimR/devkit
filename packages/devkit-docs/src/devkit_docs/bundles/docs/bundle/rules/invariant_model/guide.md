# [RULE-invariant-model] Invariant Model

## 1. Overview

A subject with states has a TLA+ model in `<INV ID>/model/` beside its invariant document. `devkit docs model check`
runs it and, when every configuration gives its expected result, writes `record.json` with a digest of each input. This
rule compares that record with the present files, so a changed rule with an old model fails the check.

- **Phase and severity**: `linter`, `error`.
- **What is checked**: the model of every invariant document (`INV-`) that is not retired, in `docs/` and in each
  namespace.
- **What is not**: a document without a `model/` directory, a retired document, and whether model and rules say the same.
- **What it needs**: neither Java nor the checker file. It reads files and starts no program.
- **Where it reports**: at the document. When a run targets only a file of the model, at that file; when it targets only
  `.devkit/config.toml`, at that file, for every model. A deleted model file in a `--staged` or `--ci` run is reported at
  the document.

## 2. Cause of Violation

- **Stale record**: `the model of <INV ID> has not passed since these inputs changed: <names>`. The names are
  `rule:<slug>`, `subject`, `file:<name>`, `manifest` (the `model` list or a `[[run]]` entry) and `checker` (its version
  or SHA-256).
- **No usable record**: `record.json` is missing, malformed, of another version or of another document.
- **Merged records**: `no single run covered the present combination`. Two branches ran the model separately.
- **`MODEL_MANIFEST_INVALID`**: `model.toml` is missing or malformed; a `.cfg` file is not listed exactly once; a
  listed file does not exist or is a symbolic link; a `temporal` entry's configuration does not list exactly one
  property; a rule stands in neither list or in both; the slug of a rule in `model` occurs in no `.tla` file;
  `uncovered` lacks an active rule that a planned rule in `model` replaces; a planned rule in `model` opens with a
  `Replaces` sentence that is not exactly `Replaces **<name>**.`; or the document has no `Subject` section.
- **`MODEL_CHECKER_UNDECLARED`**: `[tool.docs.models]` of `.devkit/config.toml` lacks a valid `path`, `version` and
  `sha256`.

While the manifest or the checker declaration is invalid, the record is not compared.

These changes need no new run: line breaks and repeated spaces, the item number, a removed `[planned]` or `[partial]`
marker, a removed `Replaces **<name>**.` sentence, the ID of another document in a reference, and the `uncovered` list.

## 3. Remediation

Not fixable.

1. For an invalid manifest or checker declaration, correct the entry that the message names.
2. For a changed rule or subject, carry the change into the `.tla` files first. A run on the old model proves nothing
   about the new text.
3. Run the command that the message names, `uv run devkit docs model check <INV ID>`. If Java or the checker file is
   missing, report that the model has not run.
4. Commit the `record.json` it writes. Never edit it by hand, and run the model again after a merge.

Read the `docs:invariant-writing` instruction before you change a model.

## 4. Configuration

No settings. The rule reads the checker declaration:

```toml
[tool.docs.models]
path = "~/.cache/devkit/tla2tools-1.7.4.jar"
version = "1.7.4"
sha256 = "<64 lower-case hex digits>"
```

## 5. Exceptions

No inline suppression. A new rule that the model does not represent goes into `uncovered` and needs no run.

## 6. Example

```toml
# docs/direction/invariants/<area>/<INV ID>/model/model.toml
[rules]
model = ["<INV ID>#one-owner"]
uncovered = ["<INV ID>#named-owner"]

[[run]]
config = "Holds.cfg"
module = "Ownership"
expect = "holds"

[[run]]
config = "WithoutOneOwner.cfg"
module = "Ownership"
expect = "invariant"
violates = "OneOwner"
```
