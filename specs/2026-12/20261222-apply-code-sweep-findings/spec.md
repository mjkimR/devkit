---
id: SPEC-apply-code-sweep-findings
title: Apply the remaining agreed code sweep findings
summary: Fix three defects and correct the code, guidance, tests and documents that the code sweep of 2026-12-22 found, as the user decided for each finding.
status: in-progress
created: 2026-12-22
depends_on:
  - SPEC-compact-document-graph-cli
related_capabilities: [CAP-DOCS-document-model, CAP-DLV-adaptive-development, CAP-DLV-maintenance-sweep, CAP-HARN-agent-guidance, CAP-DLV-project-policy, CAP-DIST-essential-bundle, CAP-DIST-agent-projections, CAP-VIEW-repository-viewer]
related_usecases: [UC-run-a-maintenance-sweep]
workflow: sdd-spec-feature
---

# [SPEC-apply-code-sweep-findings] Apply the remaining agreed code sweep findings

## 1. Problem Statement & Motivation

`MAT-graph-cli-code-sweep` records 31 findings and the user's decision on each. `SPEC-compact-document-graph-cli` applied
findings 1, 2, 5, 6, 7, 8, 11 and 25. This spec applies the other 23 with the disposition and the proof that the material
states. Numbers in this spec are the finding numbers of that material.

Three findings are defects. A rules check accepts a citation that `devkit docs resolve` rejects (12). An interrupted
`devkit spec new` leaves a bundle that blocks the rerun (16). The viewer shows an old folder list after a failed read (18).
The others remove duplicated code, contradicting guidance, wrong documents and test cost.

## 2. User Stories

- **US-1** As an agent I get one answer from the rules and from the document lookup about whether an ID exists.
- **US-2** As an agent I can rerun an interrupted command and trust what the viewer shows after a failed read.
- **US-3** As an agent I follow guidance and documents that agree with each other and with the current product.
- **US-4** As a developer I change one place for one fact, and local tests report what they leave out.

## 3. Non-Goals

**Scope Excluded** The shared plan-accept record check of finding 13, which waits for the next change of the decision record
schema. `extensions/devkit-dispatch`, P3 observations and any finding that `SPEC-compact-document-graph-cli` applied.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Agree on hidden documents (12)
- **Given** a document that cites an ID declared only in a hidden `.x.md` file or below a hidden directory
- **When** running `devkit rules check` on the citing document and `devkit docs resolve` on the ID
- **Then** both report the ID as unresolved. The index members of this repository stay the same.

### [AC-02] Roll back an interrupted creation (16)
- **Given** `devkit spec new` interrupted by `KeyboardInterrupt` while it writes the bundle
- **When** the interrupt propagates
- **Then** no file or directory of the bundle remains and the rerun succeeds.

### [AC-03] Show a failed folder read (18)
- **Given** the viewer with a loaded folder list
- **When** the tree read of the next folder fails
- **Then** the error is shown and the previous list is not presented as the list of that folder.

### [AC-04] Keep one owner per fact in code (10, 13, 14, 15, 17, 19)
- **Given** the duplicated option, history scan, status sets, link guard, image action and file labels, the constant `settled` field and the undeclared `pyyaml`
- **When** comparing the source
- **Then** each fact has one definition, both packages declare `pyyaml>=6.0.1` and the existing tests pass with the same help, errors, Git arguments and rendered output.

### [AC-05] Resolve guidance contradictions (4, 9, 20, 21, 22, 23)
- **Given** the guidance of the adaptive-dev, spec, docs and essential bundles
- **When** an agent follows it
- **Then** a batch sequence keeps its success outcomes in the current context, a new request reads its approach once from `config task-approach`, a batch lands with a failed tier only for a user-authorized failure reproduced on its base, no `docs` bundle file links to the devkit repository, the seed use case README points to its owner and an unattended sweep states what an unanswered intake item becomes.

### [AC-06] Correct the documents (3, 29, 30, 31)
- **Given** the seven documents that wait for a completed cutover, the policy docstring, the gate layout and the search help
- **When** a reader follows them
- **Then** they name a condition the reader can check, only keys that the parser accepts, existing paths and the extra `devkit-docs[search]`.

### [AC-07] Report deferred E2E files (26)
- **Given** a change whose selection includes E2E test files
- **When** running `just test-affected` without `--tier`
- **Then** the output names their count and the command that runs them. The selected tests stay the same.

### [AC-08] Cut test cost without coverage (24, 27, 28)
- **Given** the lifecycle matrix, the descendant-kill test and the snapshot wheel test
- **When** running them
- **Then** only the case `adaptive-dev` with `auto` disappears, the kill test waits on process state and fails if only the leader dies, and the snapshot test uses the shared wheel cache.

## 5. Source feedback

- `FB-viewer-decision-cites-removed-milestone`: the declared exit check `uv run devkit rules check` fails on it, so this spec
  repairs the reference.
