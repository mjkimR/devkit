---
id: PROP-compact-document-graph-cli-target
title: Living Spec targets for compact-document-graph-cli
status: draft
proposal: SPEC-compact-document-graph-cli
created_at: 2026-12-22
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
  - file: docs/decisions/2026-12/20261222-document-graph-refresh.md
  - file: docs/decisions/2026-12/20261222-ux-interaction-occurrences.md
  - file: docs/designs/documents/DESIGN-document-graph-refresh/design.md
  - file: docs/designs/documents/DESIGN-document-interactions/design.md
  - file: docs/development/reference/docs.md
  - file: docs/development/reference/gate.md
  - file: guides/INSTALL_GUIDE.md
  - file: packages/devkit-docs/README.md
---

# [Blueprint] PROP-compact-document-graph-cli: Compact the document graph commands before their first release

## 1. System Capabilities Plan

### `CAP-DOCS-document-lookup` §3.10: rule drafts

1. **Path continuation**: WHEN paths remain after a page of ordinary paths, the graph MUST report the exact total and the next offset.
2. **Page progress**: WHEN the offset is below the total, a page of ordinary paths MUST contain at least one path, reducing its hops to omitted records if they exceed the data budget together.
3. **Hidden history**: WHEN paths have depth 1 and the view omits historical documents joined to the seed by one hop in the selected direction, ordinary paths MUST report their count with the command that includes them.
4. **Filtered seed**: IF the selected view omits the seed, THEN the command MUST exit 2 with `ARGUMENT_INVALID` naming the filter that omits it and the command without that filter.
5. **Pair summary**: Replaces **Review summary**. Each hop MUST appear once in authored direction with its count grouped by physical source, source rule, relation, target and any unresolved reason, naming each cited target rule and any error of that rule.
6. **Rule-seeded evidence**: WHEN the seed names a rule, the count and detail of a first hop MUST cover only the citations that the rule selects.
7. **Single evidence command**: WHEN given a handle from paths, a matrix or a change report, detail MUST page its contributing occurrences without the options of the listing.
8. **Stale evidence**: Replaces **Changed evidence**. IF the evidence of a hop changes, THEN detail MUST refuse the handle with exit 2 and direct the caller to repeat the traversal.
9. **Stale route**: Replaces **Matrix evidence change**. IF any contributing evidence of a route changes, THEN detail MUST reject the handle with exit 2 and `ARGUMENT_INVALID`.
10. **Stale transition**: Replaces **Change evidence**. IF the evidence of a change group changes, THEN detail MUST reject the handle with exit 2.
11. **Read-only comparison**: Replaces **Read isolation**. The command MUST leave files and Git state unchanged.

### `CAP-DOCS-document-lookup`: other changes

- Remove the rules **Projection check** and **Projection disagreement**, and the `DOCS_GRAPH_MISMATCH` row of §4.5.
- Add `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph_detail.py` to `entrypoints`.
- Drop publication from the wording of **Snapshot refusal** and **Committable index**. Their conditions, codes and exits stay.
- §3.10 prose: describe the pair key, the handle kinds and the evidence each digest covers. Drop the view from the hop
  and route handles.
- §4.1: replace the `--staged --check` example and add a paged `paths` and a `detail` example.
- §4.3: give `graph paths` the keys `total`, `offset`, `limit`, `next` and `hidden`, and each hop `fragments`. State that JSON
  omits null fields of hops. List the options of `changes` without the three removed ones and move its occurrence fields
  to `detail`. State the text fields `rules`, `[RULE_ERROR]`, `[SHARED]`, `[PAGE]`, `[NEXT_CMD]` and `[HISTORY_CMD]`. Per-rule counts of
  resolved rules appear in JSON only. With a `reason`, `rules` holds the rules as written. An omitted hop keeps its distinct rule errors.
- §4.3 "UX route matrices": limit the namespace and history options to the listing, drop "in the same view" from the
  detail step, bind the handle to matrix, seed, direction, coordinate and evidence without the view, and drop the
  sentence on the citation baseline.
- The replaced rules take the names of the rules they replace, so `#changed-evidence`, `#matrix-evidence-change`,
  `#change-evidence`, `#read-isolation` and `#review-summary` keep their IDs and citations.

### `CAP-DOCS-document-model` §3.4

- Remove **Graph snapshot equivalence**, **Invalid graph baseline**, **Graph publication** and **Graph cache independence**.
- Keep **Incoming citations** unchanged. A full projection satisfies it.

### `CAP-DOCS-namespaces` §4.2

- Limit the graph entry of `--namespace` to `paths`, `changes` and `query`.

`CAP-HARN-command-mount` §4.2 already lists the five subcommands and stays unchanged.

## 2. Use Cases Plan

`UC-find-the-right-documents` names `graph` in its scope and describes no option. It stays unchanged. No screen changes.

## 3. Architecture & Decision Impact

- Promote `ADR-recompute-document-graph-comparisons` at handoff. Set `ADR-document-graph-refresh` to superseded and remove
  its traces to rules that no longer exist.
- `ADR-ux-interaction-occurrences` line 43 names the citation baseline in its consequences. Correct that reference.
- `ADR-document-graph-projection` stays in force. Its consequence that a retained index needs a freshness contract agrees
  with this change.
- `ARCH-05-2-components` line 231 assigns graph projection to the documents feature. `ARCH-05-1-containers` lines 171-172
  describe the optional engine. Neither names the baseline or the check. No structural change.

## 4. Development Conventions & Governance

- `docs/development/reference/docs.md`: lead with `refs` and `paths`. Show paging, one `detail` command and the removed
  options' replacements. Correct the truncation advice and drop the baseline text and the `DOCS_GRAPH_MISMATCH` row.
- `docs/development/reference/gate.md`: remove the optional staged document check, because no command verifies a stored
  projection.
- `guides/INSTALL_GUIDE.md`: verify the installation with `docs graph paths` and `docs graph changes --staged`, without a
  commit gate recipe.
- `packages/devkit-docs/README.md`: the same order and options.
- The `ux-writing` instruction cites `graph paths --matrix`, which stays.

## 5. System Before & After Comparison

| Task | Before | After |
| --- | --- | --- |
| List all documents citing `CAP-DOCS-document-model` with history | Impossible with `paths`: 51 of 276 sources at the highest limit | Follow `next` until null |
| Open the evidence of a listed item | Two commands. Repeat `--namespace`, `--history` and `--staged` | `graph detail HANDLE` |
| Read all incoming citations of `CAP-DOCS-document-lookup` | 85 hops, 19,857 bytes | 49 hops, about 9,300 bytes (estimate) |
| Compare with the commit index | Three optional modes and a 9.8 MB file | One mode and no file |

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | Unaffected. Identity, alias precedence and rule resolution stay in `CAP-DOCS-document-model` | `D/models/ids.py`, `D/repositories/index.py` | Existing alias and rule fixtures |
| Design | Update `DESIGN-document-graph-refresh`: keep capture and pairing, remove reuse and the baseline datasheet, describe the change handle. Update the handle datasheet of `DESIGN-document-interactions` | `D/usecases/graph_changes.py`, `D/services/matrix.py` | Replay both worked examples. Drop the deleted repository from `entrypoints`. Rewrite the authority boundary and update triggers of the first design, which cite removed rules and tests |
| Operations | Unaffected. The only recovery text concerns a cache that disappears | `docs/development/reference/docs.md` | Remove the cache paragraph |

`D/` is `packages/devkit-docs/src/devkit_docs/features/documents/`. `DESIGN-document-graph-refresh` keeps its ID, because
capabilities cite it. Its title and summary change to comparing citations across snapshots.
