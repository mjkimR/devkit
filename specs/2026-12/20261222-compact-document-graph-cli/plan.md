---
id: PLAN-compact-document-graph-cli
spec: SPEC-compact-document-graph-cli
---

# Technical Plan: `SPEC-compact-document-graph-cli` Compact the document graph commands before their first release

## 1. Constitution & Invariant Review

`ADR-recompute-document-graph-comparisons` replaces `ADR-document-graph-refresh`. `ADR-document-graph-projection` stays
in force: Markdown is the source and no graph is stored. `ARCH-05-2-components` assigns graph projection to the documents
feature and forbids repositories to import services. `ARCH-08-1-agent-output` owns the sentinel format.
`ARCH-05-1-containers` describes the optional engine. None names the baseline or the check. No other conflict.

## 2. Architecture Overview & Impact

All code stays in the documents feature of `devkit-docs`. No package, feature edge or dependency changes.

| Module | Change |
| --- | --- |
| `models/graph.py` | `View.shows(node)` is the only visibility test. `Graph.select(view)` applies it. `encode` is the only JSON encoder. |
| `services/graph_page.py` (new) | One page builder for the record limit, byte budget, `next` and `truncated`. |
| `services/graph.py` | Pair hops, single-rule parts, path pages and hop detail. |
| `services/matrix.py`, `services/graph_changes.py` | Use the page builder and the short handles. |
| `usecases/graph.py` | Project any capture, count hidden partners, name the filter that omits a seed. |
| `usecases/graph_changes.py` | Capture, project both sides, group, page and revalidate. |
| `usecases/graph_detail.py` (new) | Choose the evidence by handle kind. |
| `repositories/graph_cache.py`, `repositories/graph_projection.py` | Deleted. |
| `cli/graph.py` | Options, `[SHARED]`, `[RULE_ERROR]` and the page lines. |

The domain rules for identity and resolution stay unchanged in `CAP-DOCS-document-model`. `DESIGN-document-graph-refresh`
and `DESIGN-document-interactions` change as the blueprint states. No operations document applies.

## 3. Component & Interface Design

```text
docs graph paths ID      [--direction in|out] [--depth 1..3 | --matrix NAME] [--offset N] [--namespace] [--history]
docs graph changes       [--staged] [--offset N] [--namespace] [--history]
docs graph detail HANDLE [--offset N]
docs graph query STATEMENT [--params JSON] [--namespace] [--history]
docs graph schema
```

| Handle | Digest input (SHA-256, 16 hexadecimal characters) |
| --- | --- |
| `h-<digest>` | Pair key, the rule of an incoming rule seed or null and every occurrence property in source order |
| `m-<matrix><direction>-<tag>-<digest>` | Matrix, direction, seed, coordinate and complete rows |
| `c-<w|s><c|h>-<digest>[-<namespace>]` | Side, history flag, namespace and paired occurrences |

- A pair key holds source ID and path, source rule, relation, target ID or written name, target path and unresolved reason.
- An incoming rule seed keeps only that fragment of each first hop. Detail compares a hop handle with each pair and with
  each single-fragment part.
- Paths JSON: `hops`, `paths`, `total`, `offset`, `limit`, `next`, `truncated` and, at depth 1, `hidden`.
- Hop JSON: `handle`, `count`, `source`, `source_path`, `source_rule`, `relation`, `target`, `target_path`, `fragments`,
  `reason`, `proposed`. An entry of `fragments` without `fragment` cites the whole document.
- An omitted hop holds `handle`, `count`, `relation`, `reason`, `rule_errors`, `proposed` and `omitted`.
- Depth 1 projects the history view once and derives the selected view from it, so `hidden` needs no second projection.

## 4. Storage & State Management

None. An existing `.devkit/transient/docs/document-graph.json` is ignored and may be deleted.

## 5. Error Handling & Edge Cases

- Keep `DOCS_GRAPH_SNAPSHOT` and `DOCS_GRAPH_CHANGED`. Remove `DOCS_GRAPH_MISMATCH`.
- Reduce the largest hop first when the first path of a page does not fit. An omitted record has a bounded size, so a page
  below the total always holds a path.
- When both filters omit a seed, name both and drop both from the fix command.
- A change handle that names an unregistered namespace is refused as an unknown handle, because detail has no
  `--namespace` to correct.

## 6. Verification & Test Plan

- Unit: paging, budget, grouping, rule parts and handles in `test_graph_paths.py`, `test_graph_changes.py` and
  `test_matrix.py`.
- Integration: the CLI in process on real files and Git repositories, including two registered namespaces, both filters,
  both comparison sides, both refusal codes and unchanged bytes. The affected-test selection covers this tier.
- E2E: the module entry and a commit hook with a temporary index.
- Repository: `just lint-check`, `just check`, `uv run devkit rules check`, `just test-affected` and its E2E tier.
- AC-09: run the base checkout's CLI and this worktree's CLI against this worktree with `--limit 500`.
