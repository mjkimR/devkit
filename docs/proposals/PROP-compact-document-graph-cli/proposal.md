---
id: PROP-compact-document-graph-cli
title: Compact the document graph commands before their first release
summary: "Let agents page every direct citation, open any graph evidence with one detail command and read less output. Drop the saved baseline and self-check that give no measured benefit."
status: reviewing
created_at: 2026-12-22
target_area: capabilities/documents/
priority: high
size: L
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - docs/capabilities/documents/
    - docs/capabilities/harness/CAP-HARN-command-mount.md
    - docs/designs/documents/
    - docs/decisions/2026-12/
    - docs/development/reference/docs.md
    - docs/development/reference/gate.md
    - guides/INSTALL_GUIDE.md
    - packages/devkit-docs/
  excludes:
    - extensions/devkit-viewer/
    - extensions/devkit-dispatch/
    - docs/ux/
    - scripts/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-compact-document-graph-cli] Compact the document graph commands before their first release

## 1. Background & Hypothesis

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

## 2. Technical Spike Questions

- **Q1.** What does a page of paths count at depth 2 or 3, and what does an exact total cost on a hub document?
- **Q2.** What does one text line and one handle represent when a source cites several rules of one document?
  Check that JSON consumers keep every fragment and that `detail` reopens the same evidence.
- **Q3.** How does `graph detail` tell a change handle from a hop handle, and which inputs must the handle carry
  so that the caller repeats no option that the handle already fixes?
- **Q4.** Which behavior of the removed baseline and check must a remaining test still protect?

## 3. Proposed Design & Impact

Keep five subcommands and remove four options.

```text
docs graph paths ID    [--direction] [--depth | --matrix] [--offset]
docs graph changes     [--staged] [--offset]
docs graph detail HANDLE [--offset]
docs graph query STATEMENT [--params]
docs graph schema
```

Removed: `changes --refresh`, `changes --check` and `changes --detail`. `changes` always projects both snapshots.
`ADR-document-graph-refresh` selected a saved baseline, so a new decision supersedes it.

**Scope excluded.** No change to Cypher syntax, graph labels or relationships, matrix routes, `docs refs`,
`docs show`, the parse memo or link policy. No persistent graph store.

## 4. Lifecycle & Retirement Criteria

- Paging every direct citation of `CAP-DOCS-document-model` with history yields the same source set as `docs refs`.
- `graph changes` returns the same groups and evidence before and after the removal on clean, edited, staged and
  unborn inputs.
- The 85-hop sample of `MAT-graph-cli-code-sweep` §4 needs at most 60% of its 19,857 bytes of text.
- Removed options exit 2 and each named replacement does the job.
