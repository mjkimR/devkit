---
id: SPEC-viewer-sigint-test
title: Make the Viewer shutdown test independent of inherited SIGINT handling
summary: Exercise clean Viewer shutdown even when the test runner ignores SIGINT.
status: planned
created: 2026-12-26
related_capabilities: []
related_usecases: []
workflow: sdd-spec-bugfix
---
<!-- devkit:skeleton -->

# [SPEC-viewer-sigint-test] Make the Viewer shutdown test independent of inherited SIGINT handling

## 1. Problem Statement & Motivation

Handed off from proposal PROP-viewer-sigint-test on 2026-12-26.
- **Preserved Materials**: `docs/decisions/materials/2026-12/20261226-viewer-sigint-test`

**Purpose.** The Viewer shutdown test exercises keyboard interruption even under a background runner.

## 2. Defect Characterization

- **Current behavior**: <trigger, environment and the observed wrong result, with evidence>
- **Expected behavior and its basis**: <the result the existing contract requires, citing its capability, invariant document, use case, ADR or test>
- **Behavior to preserve**: <call paths, input boundaries and contracts that must keep working, with their tests>
- **Reproduction conditions**: <the command, data and environment that reproduce the defect>

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Observe the same shutdown from both callers

- **Given** a regular caller and one ignoring SIGINT
- **When** each runs the Viewer serve test
- **Then** the child handles SIGINT and exits cleanly with status zero within the existing timeout. Leave the caller's signal disposition and production code unchanged.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### Request

Give the test child in `extensions/devkit-viewer/tests/integration/features/browse/test_cli.py` the normal Python interrupt handler before it runs the Viewer CLI. Check the same clean shutdown and zero exit status from a regular caller and from a caller that ignores SIGINT. Preserve the timeout, parent signal disposition and production CLI behavior.

### Rationale

An ignored interrupt can survive process launch. A background test runner can therefore time out even when the Viewer handles an ordinary keyboard interrupt correctly. The test should exercise the intended shutdown path in either environment.

### Source feedback

- `FB-viewer-serve-test-inherits-ignored-sigint`

