---
id: SPEC-code-sweep-coverage-protocol
title: Add mktemp scratchpad, checklist coverage tracking, and run protocol reference to code-sweep
summary: Extract code-sweep's protocol into a dedicated reference and add an mktemp -d scratchpad plan, section-level coverage tracking, cross-module digests with central probes, and a pre-decision gate to cut omissions on large sweeps without bloat.
status: in-progress
created: 2026-12-12
related_capabilities: [CAP-DLV-maintenance-sweep]
related_usecases: [UC-run-a-maintenance-sweep]
workflow: sdd-spec-feature
---

# [SPEC-code-sweep-coverage-protocol] Add mktemp scratchpad, checklist coverage tracking, and run protocol reference to code-sweep

## 1. Problem Statement & Motivation

A decision for every finding can hide skipped checks. A comparison of planned and reviewed scope
exposes omissions before the developer decides. See `MAT-code-sweep-coverage-evidence` for the
recorded baseline and limits and `ADR-code-sweep-coverage` for the approved write boundary.

## 2. User Stories

- **US-1**. As the developer in `UC-run-a-maintenance-sweep`, I want to see the paths and checklist
  groups still unchecked before I decide, even if all local batches report zero findings.
- **US-2**. As the agent, I need a private plan and cross-batch evidence so that I can verify a claim
  spanning two modules without giving finders write access or changing the checkout.

## 3. Non-Goals

- **Scope Excluded**. No checklist expansion, additional area, persistent index, cross-run recovery,
  runtime, feature dependency, subagent change, workflow gate, automatic application or recall guarantee.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] One required protocol

- **Given** an explicit invocation selecting tests and cleanup
- **When** the agent reads the router
- **Then** it loads the shared protocol before Start and only the selected checklists at their triggers,
  including tests before baseline collection. The eight area links remain ordered. Each file is at most
  12,288 bytes and contains no repository document ID.

### [AC-02] Private plan and fallback

- **Given** a known scope and a safe temporary parent
- **When** the agent plans the run
- **Then** it creates one verified private directory outside the checkout and Git metadata with
  `mktemp -d`, shares only inline evidence with read-only finders and attempts cleanup on exit or handled
  stop. Unsafe or denied storage produces a disclosed inline plan and gaps for lost evidence.

### [AC-03] Account for paths and checklist groups

- **Given** multiple batches, root configuration and a partly checked group
- **When** the agent reconciles intake and returns
- **Then** each path has one assignment per applicable area or a named gap. Each derived group has
  evidence and a checked count with keys, clean status, reasoned exclusion or reasoned gap retaining
  confirmed keys. Post-change proof is checked for attachment only. Dropped and P3 counts stay separate.

### [AC-04] Cross-batch verification

- **Given** two locally clean batches with incompatible defaults
- **When** the area finishes Find
- **Then** one comparison precedes Verify using common probes and digests of at most eight lines per
  applicable batch. Both locations and cost require independent confirmation before presentation.
  Unreviewed overflow or a missing comparison leaves a gap. One batch needs neither digest nor comparison.

### [AC-05] Decisions and completeness

- **Given** a partial, empty or unattended run
- **When** the agent reaches the single decision round
- **Then** it reconciles once before decisions and shows gaps first. Zero presentable findings gives
  `decided` with zero pending. Unanswered findings remain pending. The report claims completeness only
  for fully covered, current areas without pending decisions. No change is applied.

### [AC-06] Two freshness comparisons

- **Given** evidence changed since intake, including a change within an already dirty path
- **When** the agent presents findings and closes the report
- **Then** it rechecks or withholds changed evidence before presentation. At exit it marks stale evidence
  against presentation versions, preserves decisions and separately reports unexpected changes since
  intake as unmet completion checks without restoring edits.

## 5. Security and privacy

Only the main agent writes private notes. Keep source copies, secrets and raw logs out of notes and
keep scratch paths, secrets and raw logs out of the report. The report is the only repository write.
