---
id: PLAN-starter-ledger
spec: SPEC-starter-ledger
---

# Technical Plan: `SPEC-starter-ledger` Preserve starter origins across checkouts

## 1. Constitution & Invariant Review

Keep presence-only ownership in CAP-DIST-workspace-ownership. No new lifecycle requirements.

## 2. Architecture Overview & Impact

Reuse distribution's transaction and the existing docs ledger. No new dependency edges. Reflect the format in DESIGN-starter-origins.

## 3. Component & Interface Design

Share the validated codec in devkit-dist. Sync plans changes for docs starters and explicit comparison reads the portable ledger first.

## 4. Storage & State Management

Track .devkit/docs-skeleton.json. Merge only recorded origins and actual creations. Leave unknown origins unknown.

## 5. Error Handling & Edge Cases

Fail before transaction writes on unsafe or invalid metadata. Leave unrelated presets alone.

## 6. Verification & Test Plan

Test creation, re-creation, migration, dry-run, locked sync, unsafe paths and a checkout without a receipt. Run repository checks.
