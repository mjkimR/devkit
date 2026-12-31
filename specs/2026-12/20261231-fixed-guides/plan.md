---
id: PLAN-fixed-guides
spec: SPEC-fixed-guides
---

# Technical Plan: `SPEC-fixed-guides` Manage common documentation guides and preserve local notes

## 1. Constitution & Invariant Review

Preserve foreign-file and seed ownership.

## 2. Architecture Overview & Impact

Use a docs document asset, the distribution journal and existing rule runner. No new feature edges.

## 3. Component & Interface Design

Use a shared renderer and path-bound marker to compare installed guide bytes and guard upgrades.

## 4. Storage & State Management

Track six visible guides in Git. No separate ledger. Keep LOCAL.md project-owned.

## 5. Error Handling & Edge Cases

Reject unknown content and links. Accept earlier receipt fields on read.

## 6. Verification & Test Plan

Test selection, recovery, edits, snapshots, local notes and actual consumers.
