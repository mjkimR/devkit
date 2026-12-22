---
id: SPEC-compact-document-graph-cli
title: Compact the document graph commands before their first release
summary: Let agents page every direct citation, open any graph evidence with one detail command and read less output. Drop the saved baseline and self-check that give no measured benefit.
status: in-progress
created: 2026-12-22
depends_on:
  - SPEC-document-graph-refresh
related_capabilities: [CAP-DOCS-document-lookup, CAP-DOCS-document-model, CAP-DOCS-namespaces]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-compact-document-graph-cli] Compact the document graph commands before their first release

## 1. Problem Statement & Motivation

Handed off from proposal PROP-compact-document-graph-cli on 2026-12-22.
- **Preserved Materials**: `docs/materials/2026-12/20261222-compact-document-graph-cli`
- Target Docs Blueprint: `PROP-compact-document-graph-cli-target` (Living Spec targets for this plan and reconcile.md)

An agent asks which documents cite a capability before changing it. For a widely cited capability
`devkit docs graph paths` stops partway and offers no next page. The same command spends over a quarter
of its text on 64-character handles. `MAT-graph-cli-code-sweep` holds the measurements and the user's
decisions on findings 1, 2, 5, 6, 7, 8, 11 and 25, which this spec delivers. `MAT-compact-document-graph-cli`
holds the evidence for the paging, grouping and handle choices.

No release tag contains `docs graph`. Changing its options and output before the next release breaks no released
contract. Consumers pinned to a Git revision are unknown.

## 2. User Stories

- **US-1** As an agent about to change a document I can read every document that cites it, page by page.
- **US-2** As an agent I can open the citations behind any listed hop, route or change with one command and its handle.
- **US-3** As a reviewer I can compare citations with HEAD without a cache to manage or a mode to choose.
- **US-4** As an agent I learn which filter hides a document and which command shows it.

US-1 and US-4 serve `UC-find-the-right-documents`.

## 3. Non-Goals

**Scope Excluded** Cypher syntax, graph labels and relationships, matrix grouping and fields, `docs refs`, `docs show`,
the parse memo, link policy, a persistent graph store and the default namespace of a graph view.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Page every path
- **Given** a seed with more paths than `--limit` at depth 1, 2 or 3
- **When** following `next` from `--offset 0` until it is null
- **Then** the concatenated pages equal the unpaged order without repeats, every page reports the same exact `total` and each page holds every hop that its paths use. An offset at or above the total returns no path and a null `next`.

### [AC-02] Advance within the byte budget
- **Given** hops that fit 65536 bytes alone but not together on one path, or one hop that does not fit alone
- **When** a page starts at that path
- **Then** return that path with as many hops as necessary reduced to records with `omitted`, stay within 65536 bytes and move `next` forward. An omitted hop keeps its handle, count, relation, unresolved reason and distinct rule errors.

### [AC-03] Group a hop by document pair
- **Given** a source passage owner that cites several rules of one document, some of them missing
- **When** tracing paths
- **Then** return one hop with the total count and one `fragments` entry per cited rule with its count and error. Text lists the resolved rules in `rules` and prints one `[RULE_ERROR]` line per failed rule. JSON omits null fields of hops.

### [AC-04] Keep a rule seed exact
- **Given** a source that cites two rules of one capability
- **When** tracing one of the rules with `--direction in` and opening the handle
- **Then** the count and the occurrences cover only the citations of that rule.

### [AC-05] Open any evidence with its handle
- **Given** a handle from ordinary paths, either matrix, `changes` or `changes --staged`, listed with or without `--history` and `--namespace`
- **When** running `devkit docs graph detail HANDLE`
- **Then** page its occurrences without other view options. After an edit to an unrelated document the handle still opens. After a change to its evidence, or for an unknown handle, exit 2 with `ARGUMENT_INVALID` and a fix that names the command of that handle's kind.

### [AC-06] Report hidden historical documents
- **Given** historical documents joined to the seed by one hop in the selected direction
- **When** tracing depth 1 without `--history`
- **Then** `hidden` equals the number of partner documents that `--history` adds, and text prints the `[HISTORY_CMD]` that lists them. Above depth 1 no `hidden` field appears.

### [AC-07] Name the filter that omits the seed
- **Given** a historical seed without `--history`, or a seed outside `--namespace`
- **When** tracing paths or a matrix
- **Then** exit 2 with `ARGUMENT_INVALID`. The message names the filter and the document's status or namespace, and the fix holds a command that succeeds.

### [AC-08] Compare without stored state
- **Given** clean, edited, staged or unborn inputs
- **When** running `devkit docs graph changes` with or without `--staged`
- **Then** report the same groups and paired evidence as before this change and write no file. Exit 2 with `DOCS_GRAPH_SNAPSHOT` for an unreadable input and with `DOCS_GRAPH_CHANGED` for an input that changes during the run. `--refresh`, `--check` and `changes --detail` exit 2 as unknown options.

### [AC-09] Shorten the text
- **Given** the incoming citations of `CAP-DOCS-document-lookup` in this repository
- **When** both versions list all of them with `--limit 500` against one checkout
- **Then** the new text needs at most 60% of the earlier bytes. Facts equal on every hop of a page appear once in `[SHARED]` and depth 1 prints no `[PATH]` line.

### [AC-10] Select the graph CLI tests
- **Given** a change to `cli/graph.py` only
- **When** running `just test-affected --list`
- **Then** the selection without the E2E tier includes the graph CLI tests.
