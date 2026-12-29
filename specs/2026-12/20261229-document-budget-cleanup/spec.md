---
id: SPEC-document-budget-cleanup
title: Keep capability guides within their reading budgets
summary: Tighten four current capability documents without losing contracts or changing rule IDs. Preserve three completed inventories with exact historical byte limits.
status: in-progress
created: 2026-12-29
related_capabilities: [CAP-DLV-delivery-workflows, CAP-DOCS-document-lookup, CAP-DOCS-document-model, CAP-GOV-spec-rules]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-document-budget-cleanup] Keep capability guides within their reading budgets

## 1. Problem Statement & Motivation

**Purpose.** Agents need a shorter route through the document model, lookup, delivery and governance contracts.
Tighten the four active owners within their existing byte budgets, keeping the same readers, obligations,
exceptions, references, evidence and rule IDs. Preserve the completed comparison and target inventories
byte for byte, with an exact path and measured ceiling for each of the three historical warnings.
Confirm the hygiene result and unchanged lookup behavior. Leave general limits and runtime behavior alone.

## 2. User Stories

- **US-1** As an agent, I can look up a rule and its evidence with less prose to read.
- **US-2** As a maintainer, I can spot fresh growth without rewriting completed inventories.

## 3. Non-Goals

**Scope Excluded** includes rule or runtime changes, new document owners, edits to completed work,
higher active limits, exclusions and changes to shared defaults.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Read current contracts

- **Given** the four active documents named above and the reader priority in `ADR-documentation-purpose` §4,
- **When** an agent reads them or calls `devkit docs show` on any existing rule,
- **Then** delivery fits 73,728 bytes and the others each fit 65,536 bytes. All 338 rules keep their names,
  IDs, markers, status, tests, decisions, entrypoints and meaning. Preserve references, public fields,
  precedence, exceptions and failure behavior even where that costs space. Wording and grouping may change.

### [AC-02] Retain historical evidence

- **Given** the three completed inventories identified in the assignment and `RULE-file-length` §5,
- **When** the maintainer runs hygiene,
- **Then** only those paths get new, explained limits at their measured sizes. Their bytes stay identical.
  Further growth remains reportable. The seven warnings disappear without exclusions or other policy changes.
