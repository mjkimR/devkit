---
id: ADR-area-rollup
title: Computed area rollup command
summary: For agents asking an area's live status, we add a read-only devkit docs area command computed from the document index, reference edges and parsed ADR traces in the evidence feature, to answer in one call without stored snapshots, accepting one more lookup command.
proposal: SPEC-area-status-rollup-and-adr-traces
supersedes: [ADR-active-work-overlay]
status: accepted
created_at: 2026-12-09
---

# [ADR-area-rollup] Computed area rollup command

Superseded in part by `ADR-volatile-remark-store`: the clause placing the rollup in `devkit_docs.features.evidence` with no new feature edge; `area --with-remarks` adds the edge from `evidence` to `remarks`.

Superseded in part by `ADR-cli-leaf-pruning`: the clause that `devkit docs area AREA` computes the rollup; `AreaRollupUseCase` computes it as a library use case with no command.

## 1. Context & Problem Statement

An area's live status spans capabilities with their rule status, use case, UX, design and domain documents, decisions,
operations guides and in-flight work. Only capability-area documents carry a frontmatter `area`; decisions and
operations guides relate to an area through references, and a decision whose trace writes the ID without backticks
yields no reference edge (`CAP-DOCS-document-model` section 3.3). `devkit docs list --area`, `evidence --area` and
`refs` each show one slice, so agents join them by hand.

## 2. Decision Drivers

- One call answers an area's status for an agent, in text and JSON (`ARCH-08-1-agent-output`).
- Nothing derived is committed or hand-maintained.
- Fast by default: no test collection or Git read unless asked.
- No new feature dependency edge and no devkit-docs dependency on devkit-spec.

## 3. Considered Options

- **A. New `devkit docs area AREA` command in the `evidence` feature** (selected): one projection of the index, rule
  status and parsed traces; one more command to maintain.
- **B. Extend `list --area` with rollup lines**: no new command, but changes a paged per-document listing into a
  mixed summary and breaks its one-record-per-document contract.
- **C. Extend `evidence --area`**: already counts rule status per area, but its contract is test evidence; decisions,
  documents and active work would stretch it.
- **D. Committed generated status pages**: readable without the CLI, but stale between regenerations.

## 4. Decision Outcome

Chosen option: A, because it meets the one-call and no-snapshot drivers without changing the contracts of `list` or
`evidence`, and the `evidence` feature already owns rule status, so no edge is added.

- `devkit docs area AREA` computes the rollup from the index on each call and writes nothing. → `CAP-DOCS-document-lookup#area-rollup` (MUST)
- Membership is the exact frontmatter `area`; an unknown area fails and lists the known ones. → `CAP-DOCS-document-lookup#area-membership` and `CAP-DOCS-document-lookup#unknown-area` (MUST)
- Decisions relate to the area through reference edges and parsed outcome traces; superseded decisions are left out. → `CAP-DOCS-document-lookup#related-decisions` (MUST)
- Evidence and active work are opt-in layers. → `CAP-DOCS-document-lookup#evidence-opt-in` and `CAP-DOCS-document-lookup#area-active-work` (MUST)
- The rollup lives in `devkit_docs.features.evidence` with no new feature edge.

Supersedes in part `ADR-active-work-overlay`: clause 5, which computes active work only in `show` and `list --active-work`; `area --active-work` computes it too.

## 5. Consequences

- Positive: agents get area status in one call; decisions traced without backticks still count.
- Negative: one more lookup surface whose sentinels must stay stable.
- Follow-up: `SPEC-volatile-remarks-store` adds its remark layer to this command, `SPEC-area-blockers-overlay` may add
  a blockers layer, and `SPEC-viewer-area-status-view` renders the command's JSON in the viewer.

## 6. Confirmation

Contract tests on `AreaRollupUseCase` and its area object (`ADR-cli-leaf-pruning` removed the `area` command and its
sentinels); `RULE-architecture` for the feature placement; the restating rules of Decision Outcome.
