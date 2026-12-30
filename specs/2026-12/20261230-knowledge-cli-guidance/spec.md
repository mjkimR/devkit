---
id: SPEC-knowledge-cli-guidance
title: Guide agents to search Knowledge and trace its sources
summary: "Use Knowledge search with an English rewrite for open findings. Trace cited Materials without writing the parse memo and distinguish ordinary document resolution."
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-DOCS-docs-bundle, CAP-HARN-agent-guidance, CAP-DIST-essential-bundle, CAP-DIST-agent-projections, CAP-DOCS-document-lookup, CAP-DOCS-document-search]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-knowledge-cli-guidance] Guide agents to search Knowledge and trace its sources

## 1. Problem Statement & Motivation

**Purpose.** Help an agent looking for an explanation find the right sense and verify its sources without scanning files first.

Both Scouts in the initial observation reached findings through file searches alone. The docs and development
contexts named an instruction without giving the first query. Its example for tracing a citation also used
a generic Material lookup that can write the transient parse memo.

## 2. User Stories

- **US-1** As an agent following `UC-find-the-right-documents`, I want the first applicable lookup to combine the report with a neutral English rewrite.
- **US-2** As a reader, I want to check the evidence for the exact claim while keeping Knowledge lookup read-only.

## 3. Non-Goals

**Scope Excluded** Changes to ranking, supported languages, runtime, CLI or storage, new required context reads outside finding discovery, broader authority, automatic curation and rewriting raw Materials.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Discover an unresolved finding

- **Given** an unfamiliar term, symptom, method or pattern leaves a reusable internal or external finding open within permitted docs access
- **When** an agent starts in docs, SDD including Planning, Adaptive or an authorized Scout assignment
- **Then** before broad file search the docs and development contexts give the query and Scouts follow the project guidance for `uv run devkit docs search "<original>" --query "<neutral English rewrite>" --kind knowledge --limit 5 --explain` and the shared `knowledge-usage` procedure.

Under global/intent/english-search §Priority and §Left open, the agent supplies English.
The original is supplementary and can miss results alone. An English report can use a concise equivalent.
Compare meanings when needed and show the exact address before trusting a hit.
A repository-only search includes prior observations or experiments when permitted by the assignment.
A generic Scout takes the command from the project and uses the same arguments.

### [AC-02] Preserve scope and stopping points

- **Given** a settled question, trivial or direct check of current state, known address, project decision or assignment that excludes discovery
- **When** the agent selects its evidence
- **Then** no discovery search is required for those cases. Follow known addresses directly and decisions by metadata alone. Respect the early Scout return and all read, research and disclosure limits.

When docs are unavailable or a result is empty, identify the gap and continue independent work.
Keep generic Scout support optional. Preserve the read-only default and curation triggers of
global/intent/docs-knowledge §Priority and the decision route of `ADR-direct-scout-discovery` §4.

### [AC-03] Trace a citation without writing a memo

- **Given** an exact Knowledge page or entry with a Material citation
- **When** a reader resolves that address together with one or more Material IDs
- **Then** valid paths resolve with exit 0. An unresolved ID gives exit 2 with partial results. Neither case writes a memo, index, catalog or vectors.

Check the actual evidence row, cited passage, revision, access and limits. Joint resolution alone proves no link.
A standalone Material lookup can create or update the ordinary transient memo under
`CAP-DOCS-document-model#memo-writes`. Keep the raw evidence unchanged.
