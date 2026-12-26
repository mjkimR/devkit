---
id: PLAN-invariant-documents
spec: SPEC-invariant-documents
---

# Technical Plan: `SPEC-invariant-documents` Collect behavior rules in invariant documents

## 1. Constitution & Invariant Review

- `ADR-invariant-documents`, `ADR-invariant-models` and `ADR-request-ownership-cases` decide the change and name what they
  supersede in part. No further ADR is needed.
- `ADR-decision-context` keeps the permission of a session to record a lasting answer. The replaced session rule carries it.
- `ADR-adaptive-host-discretion` and `ADR-active-orchestrate-delegation`: moved Adaptive text adds no duty, and the text of
  `/orchestrate` is not touched.
- `CAP-DIST-content-packages`: bundle text cites no document of this repository, so `shared-backlog` restates the rules.
- `ARCH-05-2-components`: the new feature `invariant_models` and its two edges are declared in `.devkit/architecture.toml`.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `devkit_docs.features.documents` | Kind `invariant` in the kind table, a `rules` fact per kind, relation field `invariants`, ID grammar, `models` key of `[tool.docs]` |
| `devkit_docs.features.governance` | Path, support and relation checks of the kind; `RULE-invariant-model` |
| `devkit_docs.features.evidence` | Selection, `show` and area rollup for both kinds with rules |
| `devkit_docs.features.invariant_models` (new) | Manifest, digests, record, TLC run, `devkit docs model check` |
| `docs` bundle | Template, `invariant-writing`, ownership split, `shared-backlog` with the 23 rules |
| `development` bundle | Wording for rules of both kinds, the `spec-sync` exception, the retry step |
| `devkit-viewer` | Listing and linking of the kind, rebuilt page |
| `scripts/`, `justfile`, `ci.yml` | Fetch script, recipe and a CI job for the real models |

Reuse: `documents/models/kinds.py#definition` for the fact whether a kind has rules,
`documents/models/ids.py#split_citation` for citations, `governance/services/role_artifacts.py` for support files, the
`devkit_core.core` file and process helpers for atomic writes and bounded subprocesses.

New persisted formats and derivations: `model.toml` is written by authors, so CAP-DOCS-invariant-models lists it as an
interface. Fields, order and digest input of `record.json` belong to DESIGN-invariant-model-record. The new codes stand in
CAP-DOCS-invariant-models and `docs/reference/development/reference/docs.md`.

Formal responsibility: `PROP-invariant-documents-target` section 6 holds the assessment; `reconcile.md` records the result.

The orchestrator edits these paths by hand after the leaves of the named wave stop: `.devkit/architecture.toml` (Wave 2) and
`.devkit/config.toml` `[tool.docs.models]` and the sentence in `AGENTS.md` (Wave 3). It also writes every document under `docs/`.

## 3. Component & Interface Design

```text
devkit docs model check <INV ID> [--only <configuration>]... [--workers N] [--format text|json]
exit 0  every entry as expected; record.json written (not with --only)
exit 1  MODEL_RESULT_UNEXPECTED | MODEL_INPUT_CHANGED
exit 2  MODEL_CHECKER_UNAVAILABLE | MODEL_CHECKER_UNDECLARED | MODEL_MANIFEST_INVALID
```

```toml
# <INV ID>/model/model.toml
[rules]
model = ["<INV ID>#<slug>"]
uncovered = []

[[run]]
config = "Holds.cfg"
module = "Sample"
expect = "holds"        # holds | invariant | temporal
# violates = "Name"     # with expect = "invariant"
# timeout_seconds = 600
```

```toml
# .devkit/config.toml
[tool.docs.models]
path = "~/.cache/devkit/tla2tools-1.7.4.jar"
version = "1.7.4"
sha256 = "<64 hex digits>"
```

`governance` reads the record through a public module of `invariant_models` that computes the present digests from files. It starts no
program. The evidence `capabilities` list of a source keeps capability IDs only.

## 4. Storage & State Management

`record.json` is written atomically after a complete passing run and never by hand. A run works on a copy outside the workspace;
each TLC process has its own temporary and state directory, and the copy is removed at the end.

## 5. Error Handling & Edge Cases

- An interrupted run leaves no record and no child process.
- A deleted model file, a changed configuration and a targeted model file each reach `RULE-invariant-model`.
- A merge of two recorded branches fails by the digest over all inputs.
- A replaced capability rule keeps its old name on delivery, so its ID stays; the new names in the blueprint are draft names.

## 6. Verification & Test Plan

- Unit and integration tests per task, with a stand-in for the checker, so the suite needs no Java.
- `devkit docs model check INV-request-ownership` with the real checker for AC-14.
- `python` comparison of the 67 rules, the 14 removed rules and each hunk of `request-ownership-moves.diff` with the current
  sources for AC-11, and an independent review of the move.
- Final: `just lint-check`, `just check`, `just test-affected`, `uv run devkit rules check --ci --base <base>`,
  `uv run devkit rules check -p hygiene`, `uv run devkit sync --check`, `uv run devkit generated check`, viewer checks.
