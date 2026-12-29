---
id: CAP-DOCS-namespaces
title: Document Namespaces
summary: "Defines monorepo namespaces, packages registered in [[tool.docs.namespaces]] that keep their own Living Spec under docs/packages/<name>/, how each document's namespace is determined, and how list, knowledge, terms, search and graph select namespaces while IDs and references stay repository-wide."
area: documents
status: active
usecases:
  - UC-find-the-right-documents
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/services/namespaces.py
  - packages/devkit-docs/src/devkit_docs/features/documents/repositories/config.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/context_documents.py
created_at: 2026-10-13
---

# [CAP-DOCS-namespaces] Document Namespaces

## 1. Summary

A monorepo registers its packages as namespaces, each with its own Living Spec under `docs/packages/<name>/` (the
same layout as `docs/`). A namespace narrows what browsing shows, never what exists: `devkit docs list` and
`devkit docs search` show the selected namespace plus the global documents, while IDs, `resolve`, `refs` and the
reference rules stay repository-wide. devkit-docs owns the registry (`ADR-document-system`):
`devkit_docs.features.documents.services.namespaces` implements it.

## 2. Scope & Boundary

- **In-Scope**: the `[tool.docs]` table and its `[[tool.docs.namespaces]]` registry, namespace membership of documents, the selection options and
  the default selection, and how the rules treat namespace docs roots.
- **Out-of-Scope** (Non-Goals):
  - Namespaced IDs or per-package ID spaces. Scope Excluded: IDs stay unique across the repository and references
    cross packages freely. Rationale: a namespace prefix would change every reference when code moves between
    packages.
  - Writing the `namespace` field: `devkit spec new --namespace` (`CAP-DLV-spec-bundles`) and
    `devkit spec proposal new --namespace` (`CAP-DLV-proposal-planning`); handoff carries it.
  - `[tool.spec]` (`worktree`, `depth_escalation`, `scope`, `feedback`) and `devkit spec policy`: `CAP-DLV-project-policy`.
  - Volatile remark stores: each docs root holds its own `remarks/` (`docs/packages/<name>/remarks/` for a
    namespace), and remarks follow the selection of this capability; `CAP-DOCS-volatile-remarks`.

## 3. Business Rules & Policies

### 3.1 Registry

1. `[tool.docs]` of `.devkit/config.toml` MUST be a table whose keys are `namespaces`, an array of tables, and
   `evidence`, a table whose only key is `sources`, an array of tables (`CAP-DOCS-contract-evidence` section 3.7), and
   `models`, a table (`CAP-DOCS-invariant-models`).
2. Each `[[tool.docs.namespaces]]` entry MUST have exactly the keys `name` and `path`.
3. `name` MUST be lowercase letters and digits in words joined by `-`, and MUST NOT be `global`.
4. `path` MUST be a safe workspace-relative directory (the package's source directory) in canonical form: no `./`
   or `.` segment, no `//` and no trailing `/` (`services/api`, not `./services/api`). A non-canonical path fails
   with a fix naming its canonical form.
5. Names and paths MUST be unique across entries.
6. A namespace's docs root is `docs/packages/<name>/`.
7. A malformed `[tool.docs]` table MUST fail with `DOCS_CONFIG_INVALID` in every command that reads it, and fail a
   rules run (`DOCS_CONFIG_INVALID` attributed to the rule, exit `2`; `CAP-GOV-spec-rules`). Of `evidence`, every
   reader checks only that shape; the content of each source entry is checked only by `devkit docs evidence` and
   `devkit docs show` (`CAP-DOCS-contract-evidence#evidence-sources`), so a source typo never fails a rules run. Of `models`,
   every reader checks only that it is a table, so a wrong pin never fails another command
   (`CAP-DOCS-invariant-models#invalid-pin`).

### 3.2 Membership

Every document belongs to exactly one namespace:

1. A document under `docs/packages/<name>/` belongs to `<name>`; a move across docs roots keeps its ID and changes
   its namespace.
2. The files of a spec bundle (`specs/<YYYY-MM>/<bundle>/...`, month-level feedback excluded) or a proposal bundle
   (`docs/work/proposals/PROP-<slug>/...`) belong to the namespace the bundle's `spec.md` or `proposal.md` names in its
   `namespace` frontmatter field, so a bundle keeps its package wherever the work happens. A single-file proposal
   (`docs/work/proposals/PROP-<slug>.md`) belongs to the namespace its own `namespace` field names. A value that is not a
   registered name counts as `global` (`RULE-spec-format` reports it in a bundle's `spec.md` or `proposal.md` and in a single-file proposal).
3. Everything else is `global`.

### 3.3 Selection

1. `--namespace NAME` selects that namespace plus the global documents; `--namespace global` selects only the global
   documents. An unknown name MUST fail with `ARGUMENT_INVALID` listing the valid names, also in a workspace
   without registered namespaces (where only `global` is valid).
2. `--all-namespaces` selects every namespace. Combining it with `--namespace` MUST fail with `ARGUMENT_INVALID`.
3. Graph views default to every namespace. List, knowledge, terms, choices with a seed and search default to the namespace of the current directory: the one whose docs root contains it, else the one whose source
   `path` contains it (the deepest), else every namespace.
4. In a workspace without registered namespaces, a valid selection is always every namespace and output carries no
   `namespace` field in text.
5. Identity stays global: `resolve`, `refs` and the reference rules MUST ignore namespaces. Agents SHOULD use
   `--all-namespaces` to see cross-package impact.

6. **Background provider**: The docs bundle MUST declare `docs/reference/background` for project
   context, including projects without registered namespaces.
7. **Package background**: WHEN listing or mentioning package background, the provider MUST mirror
   the declaration at `docs/packages/<name>/reference/background` for each registered namespace.

### 3.4 Rules

The rules treat `docs/packages/<name>/` like `docs/`: `RULE-id-convention`, `RULE-spec-format`,
`RULE-traceability-link`, `RULE-code-entrypoints` and `RULE-document-summary` check its `behavior/capabilities/`, `behavior/usecases/`,
`behavior/ux/` and `system/architecture/` directories, `direction/invariants/`, its formal role homes (`system/designs/<area>/DESIGN-<slug>/design.md` bundles,
`system/domain/<area>/DOMAIN-<slug>.md` and flat `reference/operations/OPS-<slug>.md`; `ADR-area-scoped-design-bundles`) with their
support, and the archivable directories of its `_archive/`
(`CAP-DOCS-document-model#archive-placement`), as they check those of `docs/`; `RULE-id-convention` and `RULE-spec-format`
check its `work/roadmap/` and its `_archive/` (`CAP-DOCS-document-model#archive-placement`) as they check `docs/work/roadmap/`
and `docs/_archive/`, so a registered namespace keeps its
own milestones there (`ADR-namespace-milestone-roots`; `CAP-GOV-spec-rules` Milestone validation contract); `RULE-ux-links` and `RULE-ux-coverage` read its UX
documents and use cases as the global ones. At either root `reference/knowledge/<topic>/` follows
`CAP-GOV-spec-rules#knowledge-placement` and the same namespace selection as other documents.
Knowledge stays outside the background register. `RULE-steering-documents` checks a registered namespace's
`reference/background/` as it checks `docs/reference/background/`, per directory and including optional `glossary.md` and `ux-objects.md`;
`glossary.yaml` is accepted in both. A registered namespace MAY keep these registers under its steering directory
(`ADR-namespace-steering-registers`). `RULE-document-reference` resolves cited IDs and glossary Owner cells there
(`CAP-GOV-spec-rules` 3.3 and 3.14); an unregistered
`docs/packages/<name>/reference/background/` is a plain directory. `RULE-spec-format` also checks that a proposal's or
spec's `namespace` names `global` or a registered namespace, and rechecks every one of them when a run targets
`.devkit/config.toml`. Entrypoint paths of a namespace's documents stay workspace-relative, never package-relative
(`CAP-TRACE-code-entrypoints`).

Agents read the root glossary and UX object register with the selected namespace's files; local glossary definitions
apply only to that namespace, and shared rows remain global. Search synonyms follow the search namespace selection
(`CAP-DOCS-document-search#glossary-expansion`). Registers are optional. A legacy `docs/packages/<name>/glossary.md`
receives a manual migration finding; move or merge its content into `reference/background/glossary.md` with title/summary
frontmatter. No automated move or duplicate global register is created.

## 4. Interfaces & Data Contracts

### 4.1 Configuration

```toml
[[tool.docs.namespaces]]
name = "api"            # lowercase words joined by -, not "global"
path = "services/api"   # the package's source directory

[tool.docs.models]      # the TLA+ checker of the project's models (CAP-DOCS-invariant-models)
path = "~/.cache/devkit/tla2tools-1.7.4.jar"
version = "1.7.4"
sha256 = "<64 lower-case hex digits>"
```

### 4.2 Options

| Option | Commands | Effect |
| --- | --- | --- |
| `--namespace NAME` | `devkit docs list`, `devkit docs knowledge`, `devkit docs terms`, `devkit docs choices`, `devkit docs search`, `devkit docs graph paths`, `changes` and `query` | `NAME` plus global documents; `global` for the global documents only. |
| `--all-namespaces` | `devkit docs list`, `devkit docs knowledge`, `devkit docs terms`, `devkit docs choices`, `devkit docs search` | Every namespace. |
| `--namespace NAME` | `devkit spec new`, `devkit spec proposal new` | Writes the bundle's `namespace` field (`CAP-DLV-spec-bundles`, `CAP-DLV-proposal-planning`). Omitted, the field is the namespace the current directory selects (`CAP-DOCS-namespaces`, the rule on the default selection), and none outside every package. |

### 4.3 Output

- In text and JSON, `choices` identifies the source root in `source_scope` and the applicable
  root and mode in `applicable_scope` (`CAP-DOCS-document-lookup#separate-scopes`).

- Text: `list`, `knowledge`, `terms` and `search` lines carry `namespace=<name>` only in a workspace that registers namespaces.
- JSON: `list`, `knowledge`, `terms` and `search` carry `namespace` (the selection, `null` for every namespace); each document, topic, term or hit
  carries its `namespace`.

### 4.4 Error Codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `DOCS_CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_docs.base.errors.DocsConfigError` | `[tool.docs]` is not a table or has a key other than `namespaces` and `evidence`, `[tool.docs.namespaces]` is not an array of tables, an entry has keys other than exactly `name` and `path`, a name is malformed or `global`, a path is unsafe or not in canonical form, or a name or path is registered twice. |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_core.base.errors.ArgumentError` | `--namespace` names neither `global` nor a registered namespace (also when none is registered), or is combined with `--all-namespaces`. |

### 4.5 Library

`devkit_docs.features.documents.services.namespaces`: `select` (the selection of the options or the current directory), `detect` (the namespace
of a directory), `require` (validate a name), `namespace_resolver` (the namespace of each indexed document),
`living_path` (`docs/packages/<name>/X` as the `docs/X` it mirrors, for the given namespaces or, given `None`, for
every `docs/packages/<name>/`, keeping grouped paths and applying `CAP-DOCS-document-model#logical-path`;
`logical=False` keeps the archive segment for milestone placement) and `docs_roots` (`docs` plus every namespace docs root).
`devkit_docs.features.documents.repositories.config.read_docs_config(root).namespaces` reads the registry;
`devkit_docs.features.documents.models.namespace` holds `Namespace` (`name`, `path` and `docs`, the
`docs/packages/<name>` root), `GLOBAL` and `PACKAGES_DIR`. The
`devkit.config_template` entry point `docs` writes the commented `[tool.docs]` table for `devkit config template`,
with a `[[tool.docs.namespaces]]` and a `[[tool.docs.evidence.sources]]` example.
The `devkit.context_documents` entry point `docs`
(`devkit_docs.features.documents.services.context_documents.provide(root, working, directory)`) answers
`devkit get-context` for an ordinary `docs/`-rooted declared directory (`CAP-DIST-context-and-playbooks`): it MUST return
the mirror `docs/packages/<name>/<rest>` of the namespace the working directory selects (`CAP-DOCS-namespaces`, the
rule on the default selection) to list and the other registered namespaces' mirrors to mention; when the working
directory selects none, nothing to list and every registered namespace's mirror to mention; and nothing without
registered namespaces or for another directory. The provider excludes directories under previous
prefixes in `CAP-DOCS-docs-bundle#conflicting-roots`, including `decisions/<YYYY-MM>/` and the
nested milestone archive `work/roadmap/_archive/`. It mirrors `docs/decisions` and custom directories
such as `docs/decisions/context`. A malformed registry raises `DOCS_CONFIG_INVALID`, which the
command reports as a `CONTEXT_DOCUMENTS_EXTENSION_FAILED` warning.
