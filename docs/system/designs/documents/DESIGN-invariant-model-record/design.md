---
id: DESIGN-invariant-model-record
title: "Record of a passing model run"
status: active
summary: "Which inputs the record of a model run binds, how each is normalized and digested, and how a reader tells a changed input from two merged runs."
area: documents
related_capabilities: [CAP-DOCS-invariant-models, CAP-GOV-spec-rules]
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/invariant_models/services/inputs.py
  - packages/devkit-docs/src/devkit_docs/features/invariant_models/models/record.py
---

# [DESIGN-invariant-model-record] Record of a passing model run

A model run is evidence only for the text that ran. The record therefore holds one digest for each input, to name what
changed, and one over all of them, because two branches can each change one input and run the model.
`CAP-DOCS-invariant-models` decides what is an input and when a record is written.

## From text to digest

A rule changes for many reasons that change no meaning. Its digest leaves these out in this order:

1. Take the lines of the rule from its item line to its last line.
2. Drop the brackets of its marker.
3. Replace the ID of each other document in a code span or bracket reference by `<document>`, an alias included. The
   fragment stays, so a citation of another rule changes the digest. A reference to the document itself stays whole.
4. Turn each run of whitespace into one space and drop the item number.
5. Drop a leading `Replaces **<name>**.` sentence after the bold name.

The subject section goes through steps 3 and 4 without its heading. A model file is digested as bytes. The manifest is
the object `{"model": [...], "run": [...]}`: the rule IDs sorted, and the runs sorted by `config`. Each run has the keys
`config`, `module`, `expect`, `violates` and `timeout_seconds`, and an absent optional field is `null`. The checker is the
object `{"version", "sha256"}`. Both are written as compact JSON with sorted keys. Every digest is a SHA-256 in lower-case hex.

The digest over all inputs is the SHA-256 of the compact JSON list of `[name, digest]` pairs, sorted by name.

## Worked example

These two rules have the same digest:

```markdown
1. **One owner**: An order MUST have one owner (`INV-order-states#states`).
```

```markdown
4. **One owner**: [planned] Replaces **Single owner**. An order MUST have
   one owner (`INV-order-lifecycle#states`).
```

Both normalize to `**One owner**: An order MUST have one owner (`<document>#states`).`

## Datasheet: `record.json`

- **Location**: `<INV ID>/model/record.json` beside the document.
- **Encoding**: UTF-8 JSON with sorted keys, two spaces of indentation and a final newline, replaced atomically.
- **Writer**: `devkit docs model check` only. **Reader**: `RULE-invariant-model`.

| Field | Content |
| --- | --- |
| `version` | `1`. A reader treats another version as a missing record. |
| `document` | ID of the invariant document. |
| `digest` | Digest over all inputs. |
| `inputs` | Digest by input name. |

| Input name | Input |
| --- | --- |
| `rule:<slug>` | A rule in the manifest's `model` list |
| `subject` | The subject section |
| `file:<name>` | A `.tla` or `.cfg` file |
| `manifest` | The `model` list and the runs |
| `checker` | Version and SHA-256 of the pin |

```json
{
  "digest": "<sha256>",
  "document": "INV-order-owner",
  "inputs": {
    "checker": "<sha256>",
    "file:Holds.cfg": "<sha256>",
    "file:Ownership.tla": "<sha256>",
    "manifest": "<sha256>",
    "rule:one-owner": "<sha256>",
    "subject": "<sha256>"
  },
  "version": 1
}
```

## Reading a difference

If an input's own digest differs, or an input is new or gone, the reader names it. If all of them agree and only
`digest` differs, two recorded runs were merged and none covered the combination.
