---
id: SPEC-human-decision-authority
title: Identify who can change a commitment
summary: "Distinguish project and package values from background. Show who may change each commitment and what limits that authority, wherever the rule lives."
status: in-progress
created: 2026-12-25
related_capabilities: [CAP-DOCS-documentation-ownership]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-human-decision-authority] Identify who can change a commitment

## 1. Problem Statement & Motivation

`CAP-DOCS-documentation-ownership#unique-authority` tells an author where to edit.
A single passage can contain a safeguard that a person chose and a conclusion that
follows from other commitments. A link to the whole document can leave those two
bases indistinguishable. `ADR-human-decision-authority` keeps the explanation with
the particular commitment when needed.

## 2. User Stories

- **US-1** As an author, I want readers to find the basis for a choice even when its subject moves.
- **US-2** As an agent, I want to change reversible details within delegated limits while keeping
  protected outcomes and freedoms intact.

## 3. Non-Goals

**Scope Excluded** — No change to Steering layout or discovery, schema, indexing, delivery gates,
request ownership, invariant migration or model checking. No mandatory labels or approval ledger.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Apply priorities within their grant

- **Given** a project owner allows packages to tighten a 50 MiB no-charge cache budget and a package sets 30 MiB
- **When** an agent weighs speed against memory and cost
- **Then** it can choose a reversible 20 MiB cache, rejects 40 MiB under the package limit and keeps the
  project spending limit despite local preference, a glossary definition or a UX register entry.

### [AC-02] Distinguish the basis of each statement after transfer

- **Given** the trial in `MAT-authority-cases` with a capability owner and then the entire subject moved
- **When** a reader checks who may change the rules for a disputed end and cross-task return
- **Then** under both owners the reader derives the end from a validated successor and one owner,
  reopens the reasoning if a premise fails, claims no repair authority and preserves the human choice
  of confirmation even with a passing model.

### [AC-03] Preserve the cumulative effect of a protected freedom

- **Given** direct work and delegation are both protected options for a small fix
- **When** two approved recommendations to delegate would become a standing requirement
- **Then** both options remain available unless the responsible person explicitly covers that removal
  and its future extent, including by an existing decision. A gate alone supplies no such evidence.

### [AC-04] Limit the unresolved effect

- **Given** conflicting priorities without precedence or a proposed subscription outside the grant
- **When** an agent cannot justify the change
- **Then** it preserves the commitment, continues independent work and refers only the unresolved effect
  to the responsible person with limits, affected parties, cost, renewal and reversal options.

### [AC-05] Separate an exception from a revision

- **Given** the project owner allows a capped nonrenewing charge for one recovery
- **When** a reader checks the next recovery
- **Then** the task record bounds the first charge, payer, expiry and teardown, and the default is still
  free. A lasting authorization instead revises the decision and each affected contract at its owner.
  Any required ADR for a MUST exception still applies.

### [AC-06] Preserve the difference between pause and return

- **Given** the pause and return cases in `MAT-authority-cases`
- **When** the reader compares the current rule and the transfer exercise
- **Then** only the matching original task can resume a pause after applicable evidence checks.
  A conflicting checkpoint prevents resumption and a published return requires fresh pickup.
  The trial's additional publication condition stays confined to the exercise.
