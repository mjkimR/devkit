---
id: ADR-host-working-notes
title: Keep working notes with the Host
summary: "For long tasks across compaction, we keep optional notes with the Host to avoid managing identities and corrections on every dispatch, accepting that a delegate may need a fresh brief."
status: accepted
created_at: 2026-12-31
---

# [ADR-host-working-notes] Keep working notes with the Host

## 1. Context & Problem Statement

The coordinator carries decisions across many assignments. A delegate can obtain its brief again from that coordinator. Child notes require identity checks, revision management and retirement in short-lived checkouts. A saved correction still requires delivery and a check of late results.

## 2. Decision Drivers

- Preserve current user decisions when a long conversation is compacted.
- Keep routine delegation independent of local storage.

## 3. Considered Options

- Keep child records for independent recovery at the cost of a second handoff channel.
- Hide child operations in advanced instructions while continuing to support conflicting directions.
- Keep personal Host notes (selected). A delegate may need to repeat an investigation.

## 4. Decision Outcome

- The Host binds only its own thread and records outstanding work locally. → `CAP-DIST-working-context#binding`
- Delegates resume from their brief. → `CAP-HARN-agent-guidance#working-context-discovery`
- This keeps the coordinator focused on decisions without recreating the shared assignment ledger excluded by `ADR-adaptive-kernel-recast`.

## 5. Consequences

A Host can recover several investigations with one lookup. A delegate that loses context may wait for the Host. Reconsider independent notes if repeated loss on long delegated runs causes material rework.

## 6. Confirmation

Check packages/devkit-dist/tests/integration/cli/test_context.py and packages/devkit-development/tests/integration/bundles/test_working_context.py.
