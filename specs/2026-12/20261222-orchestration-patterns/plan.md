---
id: PLAN-orchestration-patterns
spec: SPEC-orchestration-patterns
---

# Technical Plan: `SPEC-orchestration-patterns`

## 1. Constitution & Invariant Review

Preserve the shared wording, standalone skills and optional review in `CAP-DIST-essential-bundle`. Keep the reply scope in `ADR-orchestration-replies`. No decision changes.

## 2. Architecture Overview & Impact

Extend the essential document preset and skill together. Catalog and spec coordinators reuse project documents.

## 3. Component & Interface Design

Coordinator → stance → selected file, or domain coordinator → selected file directly.
Use `orchestration/<pattern>.md` relative to the stance or skill. Check packaged copies for drift.

## 4. Storage & State Management

Sync deploys Markdown assets. No new per-run state.

## 5. Error Handling & Edge Cases

Keep existing delegation limits and missing-worker rules. Skip competition without an evaluator and keep unresolved objections visible.

## 6. Verification & Test Plan

Run essential deployment and standalone content tests for AC-01, catalog and spec checks for AC-02, then sync, lint, type checks and affected tests.
