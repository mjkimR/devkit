---
id: DESIGN-document-graph-refresh
title: "Comparing citations across Git snapshots"
status: active
summary: "How graph changes captures two inputs, pairs their citations and derives a handle that reopens one change."
area: documents
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-document-lookup]
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_inputs.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/graph_changes.py
  - packages/devkit-docs/src/devkit_docs/features/documents/repositories/memo.py
---

# [DESIGN-document-graph-refresh] Comparing citations across Git snapshots

A change to an alias or a rule can break citations in files Git reports as untouched.
`GraphChangesUseCase` retains the evidence for each occurrence so a reviewer can open a group
and locate both versions. `ADR-document-graph-comparisons` explains why every run projects both inputs.

## Capturing a pair

Read HEAD once per capture. Read regular blobs from the pinned tree and, for a staged comparison,
from the selected commit index. The public `commit_index` selector handles the temporary index
passed through by a hook. Stage-zero entries provide object IDs for batch reads. Comparing the
change statuses and paths under the two Git views of intent-to-add distinguishes those entries
from real empty blobs, even for a previously tracked path. Working comparisons
walk the roots strictly, including eligible untracked files. A second capture checks both identities
and texts before reporting. A read failure or a change stops the comparison.

An input manifest includes the eligible files under `docs/` and `specs/` and the regular file
`.devkit/config.toml` when present. Order by the list of directory components, then filename.
This visits the files of each directory before its children. Start a SHA-256 digest with the UTF-8
commit ID, `unborn`, `index` or `working`. For each file append NUL, UTF-8 relative POSIX path,
NUL and the 32 raw bytes of SHA-256 over file bytes.

The lowercase hex digest identifies the snapshot. Paths of unrelated files and glossary YAML
do not contribute to it. Decode text as UTF-8 with universal newlines for both indexing and replacement statements.

Capture reserved decision and envelope YAML files (`.yaml` or `.yml`) and decision PADR Markdown
under proposal and spec bundles on each side. Their paths can invalidate lightweight ownership even
without a document node. They participate in the same byte digest and UTF-8 decoding as other input.
For example, adding an envelope to a returned workspace changes its identity and prevents treating
the conflicting anchor as valid returned history. Use the namespace registrations from that snapshot.
`pickup.yaml` supplies recovery evidence outside the graph.

## Projecting both sides

Only the pinned commit can contain historical kind prefixes. Classify them by the grouped equivalent
while keeping paths and citation locations at that commit. The working tree and staged index use
grouped paths alone.

For project and package milestones, the pinned tree can use `roadmap/_archive/`,
`work/roadmap/_archive/` or `_archive/roadmap/`. Each maps to `_archive/work/roadmap/`
for classification. The index retains the original path and aliases.

Construct both indexes through supplied readers, each with the settings of its own capture. Derive the nodes including
history and namespace, apply the view, then extract the citations of every visible source. A hidden endpoint drops its
citation and never reads as unresolved.

For example, delete a target rule while leaving the document in place. Its node still has the same path and ID. References
by ID and by alias from untouched files gain a rule error on the candidate side, because their rules resolve against the
candidate index. A fourth source that cites only a referring document stays equal and cancels in pairing.

## Parse memo datasheet

Both projections can reuse an exact parse through `DocumentIndex.load` with a supplied reader.
The ordinary workspace loader writes compact ASCII JSON to
`<root>/.devkit/transient/docs/document-index.json`. Its object has `version` (6),
`fingerprint` and `entries`. Look up a workspace-relative path, then compare the lowercase
BLAKE2b-128 hex digest of the parsed text encoded as UTF-8 with surrogate pass-through.
The parser fingerprint covers the version, runtime and ordered source inputs of
`CAP-DOCS-document-model#parse-memo`. Map order does not determine identity.

A document record is `[digest, "d", payload]`. The payload is an array in this order:

```text
[id, kind, encoded_frontmatter, references, provenance, issues, aliases, alias_spans, alias_issues, rules, entries]
```

The last array preserves heading order, including invalid headings. Each item is
`[key, name, line, end_line]` with a nullable key and inclusive one-based lines.
Outside a knowledge glossary the array is empty. Each reference or provenance item stores
the following fields in parser order, with source ID and path recovered from the containing record:

```text
[target, field, line, column, start, end, bracket, rule, rule_end, entry, entry_end]
```

An entry citation has null rule fields. Its written key can be empty. The exclusive character
offset `entry_end` equals `end + 1 + len(entry)` for the ID, hash separator and key. For
other references both entry fields are null. An inconsistent pair invalidates the stored document.

For example, the memo round-trip fixture in `test_knowledge.py` stores
`[["pivot", "Pivot", 7, 8], [null, "Invalid", 9, 9]]` as its last array.
The bracketed citation on line 8 with a malformed key is
`["KN-tools", "body", 8, 15, 111, 119, true, null, null, "Bad Key", 127]`.
Keeping the written key lets the comparison record the same invalid fragment on a memo hit.

## Removing a glossary entry

A method cites the key `pivot` in a knowledge glossary. If the author changes only the display
heading, both projections resolve the same key. If the author removes that entry while keeping its
glossary and the method unchanged, the projections still pair the same source span. The candidate
retains the glossary ID and path and the written `fragment`. Its `reason` records the missing entry.
The comparison reports a lost target and detail reopens both sides. The rule fields stay clear.
Moving the glossary while keeping its ID and keys changes the path without losing the target.

## Pairing and reopening evidence

Within one source ID, path, source rule and target fragment, order occurrences by start, end and
occurrence ID. For untouched files match field, span and spelling before comparing derived relations.
For edits, cancel identical evidence, then match equal semantic sides, then equal written names.
Consume matches once in source order. Pair the last two different spellings only if each side has
one unmatched item. Report the rest separately. Group by both semantic sides.

## Handle datasheet

`graph changes` emits a handle per group, and `graph detail HANDLE` reads it in another invocation. Nothing is stored.
The form is `c-<side><view>-<digest>`, with `-<namespace>` appended for a selected namespace.

- The side is `w` for the working tree or `s` for the staged index. The view is `c` for current documents or `h` with history.
- The digest is the first 16 lowercase hexadecimal characters of SHA-256. Hash compact UTF-8 JSON without ASCII escaping,
  using backslash escapes for unencodable characters.
- Start with the array of the staged flag, namespace and history flag. Append each complete occurrence object in pair order,
  without separators. Each object starts with `source`, `source_path`, `source_rule`, `fragment`, then `before` and `after`.
- Each present side uses `relation`, `written`, `target`, `target_path`, `reason`, `rule_error`, `scope`, `proposed`,
  `statement`, then `occurrence`, `field`, `line`, `column`, `start`, `end` and `statement_line` in order. Missing values are
  JSON null.

Both snapshot identities stay out of the digest, so an edit to an unrelated document or a commit that leaves the
evidence of the group unchanged keeps the handle valid.
Detail parses the prefix, repeats the comparison for that side and view and compares the complete handle. A handle of the
staged history view of namespace `api` looks like `c-sh-0123456789abcdef-api`.

## Authority boundary

`CAP-DOCS-document-model#parse-memo`, `CAP-DOCS-document-model#memo-writes` and
`CAP-DOCS-document-model#memo-silence` own reuse, writing and fallback behavior.

`CAP-DOCS-document-model#entry-resolution` and `CAP-DOCS-document-model#graph-target-resolution`
own local key matching and the level of failure.

`CAP-DOCS-document-model#incoming-citations` owns the effect of a changed target on untouched sources.
`CAP-DOCS-document-lookup` §3.10 owns comparison, grouping, ordering, paging and refusal, with
`CAP-DOCS-document-lookup#read-isolation` for the absence of writes and `CAP-DOCS-document-lookup#change-evidence` for stale
handles.

## Update triggers

For a change in `DocumentIndex.load`, the memo version, entry fields or reference offsets, recheck
the datasheet with `uv run pytest packages/devkit-docs/tests/unit/features/documents/test_knowledge.py packages/devkit-docs/tests/unit/features/documents/test_memo.py`.

When reserved paths or ownership markers change, check `CAP-DOCS-document-model` and run `uv run pytest packages/devkit-docs/tests/unit/features/documents`.

Recheck this design when `GraphChangesUseCase`, `GraphDetailUseCase`, the manifest, pairing or handle fields change.
Replay the example and the handle checks with
`uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_snapshots.py packages/devkit-docs/tests/integration/features/documents/test_graph_changes.py packages/devkit-docs/tests/integration/features/documents/test_knowledge_graph.py`.
