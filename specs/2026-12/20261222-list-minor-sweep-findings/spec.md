---
id: SPEC-list-minor-sweep-findings
title: List the minor findings of a code sweep in its report
summary: The code sweep report lists each P3 finding in one line instead of giving only a count, so that the caller can pick small fixes later.
status: in-progress
created: 2026-12-22
related_capabilities: [CAP-DLV-maintenance-sweep]
related_usecases: [UC-run-a-maintenance-sweep]
workflow: sdd-spec-feature
---

# [SPEC-list-minor-sweep-findings] List the minor findings of a code sweep in its report

## 1. Problem Statement & Motivation

`code-sweep` counts P3 findings and hides them. After the sweep in `MAT-graph-cli-code-sweep` the user asked for the useful
ones among 67 P3 findings. The report named none, so the agent had to collect them from the finder returns of that session.
In another session they would be lost.

## 2. User Stories

- **US-1** As a developer I pick small fixes from the report after I decided the important findings.

## 3. Non-Goals

**Scope Excluded** Asking for decisions on P3 findings, applying them in the sweep and the P3 rules of `review-triage`.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] List minor findings in the report
- **Given** a sweep with verified P3 findings
- **When** the agent writes the report
- **Then** the report lists each distinct P3 finding once in one line with its area, `file:line`, observation and smallest fix, and says that these lines carry no decision.

### [AC-02] Keep the decision round short
- **Given** the same sweep
- **When** the agent presents the decision round
- **Then** it gives the P3 count and that the report lists them, and asks for no decision on them. The outcome and the pending count ignore them.
