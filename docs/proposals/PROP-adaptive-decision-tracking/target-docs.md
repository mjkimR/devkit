---
id: PROP-adaptive-decision-tracking-target
title: Target Living Spec Structure for PROP-adaptive-decision-tracking
status: draft
proposal: PROP-adaptive-decision-tracking
created_at: 2026-12-22
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/development/reference/adaptive.md
---

# [Blueprint] Adaptive decision tracking

## 1. System Capabilities Plan

In `CAP-DLV-adaptive-development`:

- **Dependent choices**. WHEN reviewing changed evidence, the Host MUST identify every directly
  linked choice in the examined records and explain why it merits reconsideration.
- **Review limits**. WHEN reporting impact, the Host MUST distinguish explicit links from possible
  prose matches and disclose unresolved references and limits of coverage.

## 2. Use Cases Plan

Cover a changed shared assumption, an unrelated decision and missing links in an Adaptive session.

## 3. Architecture & Decision Impact

Keep decisions in their existing homes. Use no new required registry or workflow.

## 4. Development Conventions & Governance

Show optional links, source citations and a read-only impact review in the Adaptive reference.

## 5. System Before & After Comparison

A later session can follow recorded relationships and distinguish them from conjecture.
