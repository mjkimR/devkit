---
id: PLAN-orchestration-handoffs
spec: SPEC-orchestration-handoffs
---

# Technical Plan: `SPEC-orchestration-handoffs`

## 1. Constitution & Invariant Review

Preserve `ADR-orchestration-replies`, `ADR-impeccable-session-authority`, `ADR-impeccable-question-relay` and local precedence. No new authority or ADR.

## 2. Architecture Overview & Impact

Six independent source edits reuse the existing roles, deployment and APIs. Reconcile the six named capabilities and adjacent bundle guidance where changed.

## 3. Component & Interface Design

Coordinator → selected method → scoped assignment → checked return. Carry phase, allowed actions, material identity, stop condition and evidence across context boundaries. Use the selected review-only track only when writes can be excluded.

## 4. Storage & State Management

Use existing workspace checks and records. Preserve all user changes and leave generated receipts to host sync.

## 5. Error Handling & Edge Cases

Surface blocked inputs and uncertain attribution. Reuse evidence only against identical state and confirmed termination.

## 6. Verification & Test Plan

Each task checks its corresponding AC with targeted pytest. Run combined lint, type and affected checks, deployment parity, hygiene and independent review.
