---
id: PLAN-essential-kit-prefix
spec: SPEC-essential-kit-prefix
---

# Technical Plan: `SPEC-essential-kit-prefix` Prefix essential skill names with kit-

## 1. Architecture Overview & Impact

The existing essential preset owns the eight names. Rename the assets in place and keep all distribution logic, subagents and host policies. This reference change preserves the explicit invocation decision in `CAP-DIST-essential-bundle`. No new ADR, domain model, storage or deployment service is needed.

## 2. Component Breakdown & Interface Contracts

`essential:skills` → `skills/kit-<name>/SKILL.md` → host projection.
Use the same name for the manifest ID, source directory and frontmatter (AC-01).
Update dispatch prompts, workflow advice and installation examples. Existing receipts drive cleanup. Document how to save and reapply overrides without overwriting custom files (AC-02).

## 3. Verification & Test Plan

Run the essential projection and upgrade tests for both scenarios, then `just lint-check`, `just check`, `just test-affected` and a scan of current callers. Retain old names only in historical inputs, migration sources and unrelated identifiers.
