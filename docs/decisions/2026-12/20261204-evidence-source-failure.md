---
id: ADR-evidence-source-failure
title: Unavailable evidence source fails the report
summary: For a configured evidence source that cannot run, we fail devkit docs evidence with EVIDENCE_SOURCE_FAILED (exit 2) instead of reporting without it, to keep every status host-independent, accepting that Node becomes a precondition of evidence here.
proposal: SPEC-frontend-contract-evidence
status: accepted
created_at: 2026-12-04
---

# [ADR-evidence-source-failure] Unavailable evidence source fails the report

Superseded in part by `ADR-unavailable-evidence-source`: decisions 1 and 3, so a source whose bare command is not on PATH or that exits 69 is reported unavailable with a warning instead of failing, and the repository's worktree setup no longer installs the viewer's frontend dependencies.

Superseded in part by `ADR-warning-source-keys`: decision 1, so a source key that is invalid or does not resolve no longer fails the report; the process and index-format failures stay `EVIDENCE_SOURCE_FAILED`.

## 1. Context & Problem Statement

An external evidence source (`ADR-external-evidence-sources`) runs a project command that may need a toolchain the
host lacks: the viewer's Vitest source needs Node and `packages/devkit-viewer/frontend/node_modules`, which
`scripts/viewer.sh` refuses to run without. A report that silently left such a source out would show its rules
`unverified` on one host and `implemented` on another for the same tree, and the `spec-sync` and
`reconcile-reviewer` checks that read `devkit docs evidence --uncovered` would draw different conclusions. The user
decided that a configured source that cannot run fails deterministically with an error code (exit `2`), with no
silent degradation.

## 2. Decision Drivers

- The same tree and configuration give the same statuses on every host, or no statuses.
- One stable code and a deterministic `[FIX]` for an agent to act on (`ARCH-08-1-agent-output`).
- Consistency with the existing collection failures (`EVIDENCE_COLLECTION_FAILED`,
  `CAP-DOCS-contract-evidence#lookup-without-collection`).

## 3. Considered Options

| Option | Determinism | Cost |
| --- | --- | --- |
| A. Fail the report with `EVIDENCE_SOURCE_FAILED`, exit `2` (selected) | Statuses are complete or absent | Evidence needs every configured source's toolchain |
| B. Report without the source and add a warning | Statuses depend on the host; `--strict` alone makes it loud | A docs-only host still gets a report |
| C. Skip sources unless an option asks for them | Two report meanings to remember | Same as B by default |

## 4. Decision Outcome

Chosen option: A, because only it keeps every reported status host-independent (determinism driver) and gives one
code with a fix (agent driver).

1. IF a source's command cannot start, exits other than `0`, writes no readable index of the contract index
   format, or writes a rule ID that is invalid or does not resolve (each key listed with its code), THEN `devkit docs evidence` fails with `EVIDENCE_SOURCE_FAILED` (exit `2`) naming the source, carrying
   the last 40 lines of its output, with the source's `setup` hint as `[FIX]` when declared.
   → CAP-DOCS-contract-evidence (planned) rule "Source failure" (MUST).
2. The first failing step stops the collection: the pytest collection first, then sources in declaration order.
3. The repository's worktree setup also runs `just viewer install`, so a new worktree can run the viewer source
   where `spec-sync` and `reconcile-reviewer` collect evidence (user decision); Node and npm become preconditions of
   creating a worktree here. A failed setup stays the worktree start's `WORKTREE_SETUP_FAILED` warning
   (`CAP-WT-task-worktrees`).
4. `devkit docs show` treats `EVIDENCE_SOURCE_FAILED` like the other collection failures: it prints the lookup
   without collection and warns `RULE_EVIDENCE_UNCOLLECTED` naming the code, never `implemented` or `unverified`.
   → CAP-DOCS-contract-evidence (planned) rule "Lookup without a source" (MUST).

## 5. Consequences

- Good: an `implemented` or `unverified` status is never an artifact of a missing toolchain.
- Bad: in this repository every `devkit docs evidence` call needs the viewer's `node_modules`; a host without Node
  gets exit `2` with the `just viewer install` fix, and `devkit docs show` degrades to the lookup without statuses.
- Bad: creating a worktree here now needs Node and npm and takes the `npm ci` time; without them the start warns
  `WORKTREE_SETUP_FAILED` and evidence fails until the fix runs.
- Good: one code covers every source failure, so `spec-sync` and `reconcile-reviewer` name one more skipped-check
  code, and `devkit docs show` degrades on a renamed rule's stale tag as it does on a stale pytest marker.
- Bad: a slow or hanging source command delays every report; no timeout is added, as the pytest collection has none.
- Follow-up: if a docs-only workflow needs evidence without Node, weigh a selection option that names the sources
  to run, with its own visible status meaning.

## 6. Confirmation

The restating rules named in Decision Outcome; integration tests with a missing executable, a non-zero exit and a
malformed index.
