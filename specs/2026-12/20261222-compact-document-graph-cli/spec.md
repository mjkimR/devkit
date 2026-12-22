---
id: SPEC-compact-document-graph-cli
title: Compact the document graph commands before their first release
summary: Let agents page every direct citation, open any graph evidence with one detail command and read less output. Drop the saved baseline and self-check that give no measured benefit.
status: planned
created: 2026-12-22
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-compact-document-graph-cli] Compact the document graph commands before their first release

## 1. Problem Statement & Motivation

Handed off from proposal PROP-compact-document-graph-cli on 2026-12-22.
- **Preserved Materials**: `docs/materials/2026-12/20261222-compact-document-graph-cli`
- Target Docs Blueprint: `PROP-compact-document-graph-cli-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

An agent asks which documents cite a capability before changing it. For a widely cited capability
`devkit docs graph paths` stops partway and offers no next page. The same command spends over a quarter
of its text on 64-character handles. `MAT-graph-cli-code-sweep` holds the measurements and the user's
decisions on findings 1, 2, 5, 6, 7, 8, 11 and 25, which this proposal delivers.

No release tag contains `docs graph` (`packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py`
is absent from `v0.2.1`). Changing its options and output before the next release breaks no released contract.
Consumers pinned to a Git revision are unknown.

Settled by the user:

- Page ordinary paths and report hidden historical documents (finding 1).
- Remove `--refresh`, the saved baseline, incremental projection and `--check` (finding 2, option B).
- Shorten the text output (finding 5) and open change evidence with `graph detail` (finding 6).
- Keep `graph schema`, but lead help and references with `paths` and `refs` (finding 7).
- Name the filter that hides a seed (finding 8).
- Consolidate the repeated paging, encoding and visibility code after the removal (finding 11).
- Give the graph CLI integration tests so that `just test-affected` selects them (finding 25).

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Compact the document graph commands before their first release so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

`MAT-compact-document-graph-cli` holds the evidence for each answer.

- **Q1.** What does a page of paths count at depth 2 or 3, and what does an exact total cost? Every path counts. The
  largest traversal tried has 184,425 paths and takes 179 ms, so each depth reports an exact total.
- **Q2.** What does one line and one handle represent when a source cites several rules of one document? One hop joins
  one source passage owner (document and rule) to one target document. It lists each cited rule with its count.
- **Q3.** Which inputs must a handle carry? A hop or route handle needs none of the view options, because its evidence
  is the same in every view that shows it. A change handle carries its side, history flag and namespace.
- **Q4.** Which behavior of the removed tests must stay? Captured inputs, both refusal codes, no writes and citations
  affected from untouched sources.

### 3. Proposed Design & Impact

#### Commands

```text
docs graph paths ID      [--direction in|out] [--depth 1..3 | --matrix NAME] [--offset N] [--namespace] [--history]
docs graph changes       [--staged] [--offset N] [--namespace] [--history]
docs graph detail HANDLE [--offset N]
docs graph query STATEMENT [--params JSON] [--namespace] [--history]
docs graph schema
```

All data commands keep `--limit`, `--workspace-root` and `--format`.

| Removed | Replacement |
| --- | --- |
| `changes --refresh` | `changes` |
| `changes --check` | None. Each comparison is a clean build |
| `changes --detail HANDLE` | `detail HANDLE` |
| `detail --namespace`, `detail --history` | None. The handle is sufficient |

#### What a reader sees

The incoming citations of `CAP-DOCS-document-lookup` in this repository, shortened to three hops:

```text
[SHARED: relation=REFERENCES target=CAP-DOCS-document-lookup target_path=docs/capabilities/documents/CAP-DOCS-document-lookup.md]
[HOP: 1 handle=h-8eaf6e86e4d93f09 source=ADR-active-work-overlay rules=-,active-work-providers,list-opt-in count=3 source_path=docs/decisions/2026-12/20261207-active-work-overlay.md]
[HOP: 2 handle=h-329eb21009a5a3b9 source=ADR-archive-moves-by-author rules=- count=1 source_path=docs/decisions/2026-12/20261207-archive-moves-by-author.md]
[SUMMARY: hops=2 direction=in truncated=yes]
[PAGE: total=49 offset=0 limit=2 count=2 next=2 hidden=104]
[NEXT_CMD: uv run devkit docs graph paths CAP-DOCS-document-lookup --direction in --limit 2 --offset 2]
[HISTORY_CMD: uv run devkit docs graph paths CAP-DOCS-document-lookup --direction in --limit 2 --history]
```

The handles and hidden count are illustrative. `[PATH]` lines appear only for a depth above 1.

#### Planning decisions

1. **Page paths, not hops.** Order paths as `CAP-DOCS-document-lookup#directed-paths` states, count all of them and
   apply `--offset` and `--limit` to that order. A page prints each hop its paths use, so it reads alone.
   The byte budget can end a page early. `next` then names the first path not returned. A page below the total
   returns at least one path. If the hops of that path do not fit together, reduce them to omitted records until it fits.
2. **Group a hop by document pair.** Its key is the source document, source rule, relation, target document and
   unresolved reason. JSON carries `fragments` as objects with `fragment`, `count` and any `rule_error`, and omits null
   fields as `docs list` does. Text lists the resolved rules in `rules` and the total `count`. Each failed rule gets its own
   `[RULE_ERROR]` line with the hop number, the written fragment, the error and its count. An omitted hop keeps the
   distinct rule errors without fragments.
3. **Keep a rule seed exact.** When the seed names a rule, a first hop holds only the citations that the rule selects.
   Its count, handle and detail cover those citations and no others of the same pair. `detail` therefore compares a handle
   with each pair group and with each single-fragment part of that group.
4. **Make handles sufficient.** Use one prefix per kind and 16 hexadecimal characters of a SHA-256 digest:
   `h-<digest>` for a hop, `m-<matrix><direction>-<tag>-<digest>` for a matrix route and
   `c-<w|s><c|h>-<digest>[-<namespace>]` for a change. The change prefix names the working or staged side and the current
   or historical view. A namespace name holds only lowercase letters, digits and hyphens, so it can close the handle.
   `detail` reads the kind from the prefix, rebuilds the evidence and compares the complete handle. A change digest covers
   its side, view and paired occurrences, not the two snapshot IDs. An unrelated edit or commit then leaves it valid.
5. **Report what the view hides.** `hidden` counts historical documents that cite the seed directly, or that it cites
   directly for `out`, within the selected namespace. It appears in `[PAGE]` and JSON as in `docs list`, with the same
   `[HISTORY_CMD]`. It covers one hop, so paths above depth 1 omit it. Matrices keep their output.
6. **Name the filter.** When a filter omits the seed, the error states the document's status or namespace and its
   `[FIX]` gives the command without that filter. The code stays `ARGUMENT_INVALID`.
7. **Project once per snapshot.** `changes` projects both captures in full. Delete the cache repository, incremental
   projection, `DOCS_GRAPH_MISMATCH` and the gate recipe for `--check`. See
   `ADR-recompute-document-graph-comparisons`.
8. **Consolidate after the removal.** Put one page builder for record and byte limits in the documents services and use
   it for paths, matrices, changes and detail. Give the view one visibility method. Keep one JSON encoder and one
   endpoint description beside the graph model. No package or feature edge changes.
9. **Lead with the question.** Group help, `docs/development/reference/docs.md` and the package README start with `refs` for
   a plain "who cites this", then `paths`. They name `schema` for `query` only.
10. **Test the CLI in process.** Move `test_graph_changes.py` and `test_content_matrix.py` from `tests/e2e/` to
    `tests/integration/`, because both call the CLI in process. Keep the commit-hook case and one module-entry case in
    `tests/e2e/`. Move the rendering cases of `test_graph.py` the same way.

**Scope excluded.** No change to Cypher syntax, graph labels or relationships, matrix grouping or fields, `docs refs`,
`docs show`, the parse memo or link policy. No persistent graph store and no change to the default namespace of a graph
view.

#### Development order

Three dependent waves. The first removes the baseline, reuse and check. The second consolidates paging, visibility and
handles and adds the single detail command. The third pages and regroups paths, reports hidden documents and filtered
seeds and updates every document. Tests move with the first wave.

### 4. Lifecycle & Retirement Criteria

- Paging every direct citation of `CAP-DOCS-document-model` with `--history` yields the source set of
  `docs refs CAP-DOCS-document-model --direction in --limit 0`.
- Concatenated pages at depth 2 equal the unpaged list and its total. Three hops that fit the byte budget only
  separately still yield one path per page.
- `hidden` equals the difference in direct partner documents with and without `--history`.
- A seed omitted by the history filter and one omitted by the namespace filter each fail with a message that names the
  filter and a `[FIX]` command that succeeds.
- `graph changes` keeps its groups and evidence on clean, edited, staged and unborn inputs. The expectations of the
  existing fixtures stay, except for handles and removed options.
- A handle from `paths`, each matrix, `changes` and `changes --staged` opens with `graph detail HANDLE` alone, also when the
  listing used `--history` or `--namespace`. A fixture with two registered namespaces covers this.
- A handle from an incoming rule seed opens only the citations of that rule, also if the source cites other rules of the
  same capability.
- A change handle stays valid after an edit to an unrelated document.
- An edited citation makes its handle fail with exit 2. The `[FIX]` names the command of that handle's kind.
- All incoming citations of `CAP-DOCS-document-lookup` need at most 60% of their text before the change. The Host runs both
  versions with `--limit 500` against one checkout, because a worker checks out no other commit.
- `--refresh`, `--check` and `changes --detail` exit 2 as unknown options.
- `just test-affected --list` names the graph CLI tests after a change to `cli/graph.py`.

