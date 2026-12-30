---
sources:
  CAP-DOCS-contract-evidence: b6d362775c5c2d5bd60c230da2c104c266edd839
  CAP-DOCS-docs-bundle: 71ca9d7172e1689e8f9a1ead72a0edb65e0a33ab
  CAP-DOCS-document-lookup: 5760ddfb4eb9e2c3acff25445b0c56fa9a5b4815
  CAP-DOCS-document-model: 2256821eb03e9c7fe2173f56835a5c35cd0468ef
  CAP-DOCS-document-search: 557e6c51c3eea6d14902d43a9635a185357781d0
  CAP-DOCS-documentation-ownership: 4492b5ae2daa14adeec8beb5bdd92e9b009b5c32
  CAP-DOCS-invariant-models: 6a5893c586e285e59edfb5f9802fffe3afd9bc23
  CAP-DOCS-namespaces: c8289a411a7cc599c4af67087ebfd298dc6b9d6d
  CAP-DOCS-volatile-remarks: c5d0bc35bda9b15909fa954e8c6a06983508caed
title: Documents
---

# Documents

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use [Find the right documents](../journeys/find-the-right-documents.md) to locate a contract before changing code.
For writing, start with `uv run devkit get-context docs`. The automatically selected `docs:core` bundle supplies
instructions, templates, document rules and a `doc-writer` role. You can use it independently of spec-driven delivery.
The optional `docs:docs-skeleton` preset seeds only missing files. Your project owns those files.

## Choose a home for each fact

| Reader's question | Where to write the answer |
| --- | --- |
| What can I rely on? | A capability for observable behavior, a reference for exact syntax |
| What does a person or agent accomplish? | A use case for the journey, a UX document for each interface element |
| Why was this chosen? | A decision record |
| How does it work? | A design for mechanisms and stored data, a domain document for concepts and relationships |
| What should I do when this happens? | An operations guide pointing to the procedure owner |

Give independently maintained detail its own ID. Keep a supporting file with its parent.
A background document such as `docs/reference/background/glossary.md` explains terminology.
Look in `docs/direction/steering/` for project values and goals. Check `docs/direction/intents/`
for an intent record before asking someone to settle the same trade-off again.

To connect an action to a specific item in a UX document, end the list item under Content with
` {#item:files}` and the Trigger cell under Interactions with ` {item:files}`.
The graph links the action when exactly one item in that document has the key.

## Keep identity through changes

The index looks for Markdown under `docs/` and `specs/` with a valid frontmatter `id`
(`reconcile_id` for reconciliation). It skips READMEs, templates, dot directories, symlinks and remark stores.
A malformed file raises `DOCS_DOCUMENT_INVALID` while other documents remain available.
The same warning can name a readable backlog request or adaptive workspace with conflicting records.
That document stays in the index so you can find and repair it.

Use full IDs in relation fields or single code spans. If an ID changes, keep the old one as a same-prefix
alias in `aliases`. IDs and aliases share one repository-wide namespace. For a monorepo, register package
source paths in `[[tool.docs.namespaces]]` and place each package's documents under `docs/packages/<name>/`.

## Tell current behavior from plans

An `active` capability describes current behavior. A `[partial]` rule applies within its stated limits.
A planned rule marked `[planned]` or a document with `status: planned` describes intended work.
Neither assigns that work to a task. A proposal with `approach: unassigned` and `status: queued` holds
a request in the [backlog](delivery.md) before anyone chooses an approach.

Listings and search leave out completed spec bundles and returned adaptive attempts. Their open feedback
stays visible. Add `--history` to `devkit docs list` or `devkit docs search` to include past work.

When retiring a Living Spec document, change its status to `retired` and move it under the same docs root's
`_archive/` in one change. Preserve the rest of the path, ID and aliases. Move supporting files with their
parent and repair links. For example, a done milestone goes in `docs/_archive/work/roadmap/`. The logical
path omits `_archive/` when determining ownership, while lookups report the file's actual location.

## Inspect a rule and its evidence

```sh
uv run devkit docs show 'CAP-DOCS-document-model#archive-placement'
uv run devkit docs evidence CAP-DOCS-document-model --status unlinked
```

`show` looks up the rule, its cited decisions, entrypoints and active work. Rule lookups collect test evidence.
With document IDs alone, `show` skips collection. In pytest, a contract marker such as
`@pytest.mark.contract("CAP-DOCS-document-model#archive-placement")` names the rule the test checks.

Read the rule status alongside the test counts. `linked` means a counted test names the rule.
It says nothing about whether the test passed. `unlinked` means no counted test names it.
`planned` and `partial` take priority over those labels. If a missing evidence source could change
an otherwise unlinked result, `status=-` leaves the result open.

## Check a rule shared across capabilities

An invariant document in `docs/direction/invariants/` gives a shared rule one home.
Use `uv run devkit docs show INV-ID#slug` with the rule’s ID. If the document has a model,
`uv run devkit docs model check INV-ID` runs its configurations. A full run with the expected
outcomes writes `record.json`. A run with `--only` leaves the record untouched.
The record covers the model inputs. Check the implementation separately.

## Leave a temporary observation

A volatile remark records a caveat, diagnostic hint, unverified environment or boundary without a next action.
Use feedback for actionable work. `uv run devkit docs remarks list --signal drifted` finds remarks whose
anchor files changed or disappeared. Recheck the observation before running `uv run devkit docs remarks renew <remark-id>`.
To resolve it, remove its file under `remarks/<area>/` in an authored change. Signals alone never remove it.

## Sources

- [CAP-DOCS-docs-bundle](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md)
- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-model.md)
- [CAP-DOCS-documentation-ownership](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md)
- [CAP-DOCS-document-lookup](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md)
- [CAP-DOCS-document-search](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-search.md)
- [CAP-DOCS-namespaces](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md)
- [CAP-DOCS-contract-evidence](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md)
- [CAP-DOCS-volatile-remarks](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-volatile-remarks.md)
- [CAP-DOCS-invariant-models](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-invariant-models.md)
