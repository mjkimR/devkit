---
id: SPEC-lean-doc-guidance
title: Keep library documentation focused on actor goals and guarantees
summary: "Guide library authors to document independent actor goals, distinct outcomes and supported guarantees while preserving traceability."
status: in-progress
created: 2026-12-14
related_capabilities:
  - CAP-DOCS-docs-bundle
  - CAP-DOCS-documentation-ownership
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-lean-doc-guidance] Keep library documentation focused on actor goals and guarantees

## 1. Problem Statement & Motivation

A library can expose several APIs for one task. Turning each API into a use case repeats the same steps and
failure scenarios. Copying details from a guide or from a single implementation can also make an incidental
behavior look like a compatibility promise.

## 2. User Stories

- **US-1** As a library maintainer, I want to choose use cases by independent actor goals so I can describe a
  shared workflow once and keep each guarantee with its owner.
- **US-2** As a reviewer, I want to see what changes for the caller on failure so I can check the consequences
  without reading repeated examples.

## 3. Non-Goals

**Scope Excluded** includes runtime changes, new checks, namespace and evidence collection changes, rewriting
consumer documents and publishing a release.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Choose use cases by goal

- **Given** two APIs from different capabilities serve one actor goal and a standalone helper adds no goal
- **When** an author applies the docs bundle guidance
- **Then** one use case can cover both APIs, the helper requires no separate use case, and each actual
  capability relation retains its reciprocal links.

### [AC-02] Give each promise one owner

- **Given** a guide explains how to call a library and the implementation visits internal cache entries in insertion order
- **When** an author documents the supported guarantees
- **Then** the guidance points to the owning contract, keeps usage examples in the guide or README and leaves
  incidental ordering out of normative rules unless the library promises that order.

### [AC-03] Group equivalent examples without losing failure outcomes

- **Given** two invalid inputs cause the same refusal and a third condition allows recovery
- **When** an author maps the extensions to acceptance examples
- **Then** one example can cover both equivalent refusals and a separate example covers recovery. Each affected
  step, applicable stable code, resume or end point and guarantee remains traceable.

### [AC-04] Keep supporting assets consistent

- **Given** the instructions, templates and seeded guidance shipped by `CAP-DOCS-docs-bundle`
- **When** a reviewer compares their authoring prompts and runs `uv run devkit sync --check`
- **Then** the prompts agree on the goal and outcome criteria, retain useful links and allow an optional
  diagram for handoffs with numbered steps authoritative. The sync check exits 0.
