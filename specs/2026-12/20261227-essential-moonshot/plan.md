---
id: PLAN-essential-moonshot
spec: SPEC-essential-moonshot
---

# Technical Plan for SPEC-essential-moonshot

## 1. Constitution & Invariant Review

Follow ADR-essential-delegation-package and ADR-brief-only-moonshot-subagent. Keep the user's explicit invocation and independent designer separate. No change to INV-request-ownership.

## 2. Architecture Overview & Impact

Reuse the essential manifest, projection and package. Drop the sibling registration. No new layer, feature edge or storage.

## 3. Component Breakdown & Interface Contracts

Use essential:skills for moonshot and essential:subagents for moonshot-designer and the shared document. Update development callers and tests together.

## 4. Edge Cases

Keep skills-only installations self-contained. Preserve local customizations through documented migration steps.

## 5. Verification & Test Plan

Test selection and packaging (AC-01), caller and copy contracts (AC-02), and managed upgrade and migration (AC-03). Run lint, typing and affected tests.
