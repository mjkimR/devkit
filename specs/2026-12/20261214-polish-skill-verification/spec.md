---
id: SPEC-polish-skill-verification
title: Verify skill behavior and delegation during polishing
summary: Review execution order and delegation costs, compare changed instructions by meaning and exercise affected behavior with isolated checks. Automate repeatable structural checks without granting authority to redesign a target skill.
status: in-progress
created: 2026-12-14
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-polish-skill-verification] Verify skill behavior and delegation during polishing

## 1. Problem Statement & Motivation

Handed off from proposal PROP-polish-skill-verification on 2026-12-14.

### 1. Background & Hypothesis

At main `69eea9311`, the essential bundle's `polish-skill/SKILL.md` steps 1 and 6 map every inventory
entry to a location. A matching location cannot prove that the same actor still has the same obligation.
The adaptive-dev polish in that commit illustrates the risk in writer checks, Host-only repair and batch order.
`references/behavior-check.md` steps 1–3 sample prompts without first identifying the changed decisions.
The delegation checklist covers handoff completeness but leaves repeated discovery and coordination costs implicit.
`MAT-adaptive-agent-routing` explains why an independent review and a follow-up on the same evidence need different contexts.

## 2. User Stories

As a skill author, I want to reduce confusing instructions without changing who may act, which checks run,
or what a delegate receives. I want the review to show which decisions it exercised and where evidence ends.

## 3. Non-Goals

**Scope Excluded** — No automatic redesign, new agents, installed-copy edits, general YAML parser,
external service or target script execution by the helper.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Review execution and delegation
- **Given** a role that repeats a lookup and a recovery path that assigns a Host-only write
- **When** the critic reviews the skill
- **Then** the checklist requires both costs and conflicts to be assessed with evidence and leaves authority changes unapplied.

### [AC-02] Preserve changed meaning
- **Given** a moved default, unchanged callers and an edit turning automatic repair into a caller obligation
- **When** the Host compares the diff to the baseline
- **Then** the procedure checks both ends of the move and the affected callers, restores the changed default and requires no inventory of unchanged lines.

### [AC-03] Select isolated evidence
- **Given** listing, routing, failure-path and wording changes
- **When** the Host chooses verification
- **Then** listing checks cover a match and near-miss, execution probes exercise the changed branch in fresh contexts, and purely editorial edits allow static review. The report distinguishes gaps, reused checks and observed results.

### [AC-04] Inspect a standalone target
- **Given** a skill outside a devkit workspace
- **When** an author runs the bundled inspection script
- **Then** stable output includes Markdown sizes, trigger fields and local link checks. A clean fixture exits 0, a missing link or invalid name exits 1, and unsupported syntax is flagged for manual review. No target file changes.

## 5. Assumptions

Use the global skill without new dependencies. A manual inspection covers unavailable tools. The existing
explicit invocation and managed-copy exclusions of `CAP-DIST-essential-bundle#polish-skill` remain binding.
