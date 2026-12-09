---
id: SPEC-docs-drift-sweep
title: Documentation drift cleanup from the code-sweep docs audit
summary: Corrects documentation, agent assets and help text that disagree with the code, aligns the viewer dashboard with the producer status vocabularies and drops the viewer's unused devkit-agt dependency.
status: planned
created: 2026-12-09
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-docs-drift-sweep] Documentation drift cleanup from the code-sweep docs audit

## 1. Problem Statement & Motivation

A code-sweep docs-drift audit (main f5caad3c5) read the Living Spec, architecture and steering documents, READMEs,
guides, development references, use cases, UX documents and every bundle's agent-facing assets against the code. It
found 69 verified drifts (8 P1, 61 P2): documented entry-point groups the code never reads, a removed library function
(`run_hook`), release commands missing the now-required `--baseline`, wrong retry-mode and rule-phase vocabularies, a
wrong worktree path, stale command and asset lists (`exec`, `maintenance`, `wave`, `settle-conflicts`, five
maintenance playbooks, config tables), removed commands still documented (`workflow requests`, `bundle build`, plugin
checks) and stale help text and docstrings. Every finding was confirmed by an independent verifier that read both the
document line and the code line. `materials/findings.md` lists each finding (IDs D, A, R, G, H, B, K, U, W, S, X) with
both citations, the verifier verdicts and adjustments, and the fix groups that share one fact across files.

### Decisions (Do not re-ask; decided by: user)

1. **Apply every passed and adjusted finding as recommended** (fix-doc, add-doc, help-string and docstring fixes), using
   each verifier adjustment instead of the finder's original wording (A9, R1, R4, G2, H3, W2, W4, S5). B2 is refuted and
   stays. U3 is merged into W4. Fix each cross-batch group in one change so the same fact reads the same everywhere.
2. **G8/G9, viewer vocabulary (fix code)**: the dashboard uses the producer vocabularies. Proposal status `reviewing`
   replaces `review` in the order map, active filter and badge class. Feedback severity order is critical, blocked,
   workaround, noise; a missing severity sorts as unknown, not `friction`. Update the viewer tests and CAP-VIEW §4.1 to
   match.
3. **Q-A, viewer dependency (fix code)**: drop `devkit-agt` from `packages/devkit-viewer/pyproject.toml` dependencies
   and `[tool.uv.sources]` (no viewer source imports it), relock `uv.lock` once at the orchestrator, update ARCH-05-1-containers
   (:59 diagram edge, :154 dependency list) and record that the viewer ADR's rationale is superseded with a new note,
   never by editing the old ADR. The `viewer` release install variant then no longer brings in the harness: check
   `scripts/releases/install.py` and its tests for an assumption that it does.
4. **R1, release order**: `docs/development/ci-cd.md` §3 drops its copy of the release command order and points to the
   README "Releasing" section; keep any CI-specific facts that only ci-cd.md states, corrected (tag matches root
   VERSION; only changed distributions build).

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Documentation drift cleanup from the code-sweep docs audit so that system capabilities are extended.

## 3. Non-Goals

1. **No other behavior change**: only G8/G9 and Q-A change code; every other fix edits documents, agent assets, help
   strings, comments or docstrings to match the code.
2. **Out of scope, report-only**: renaming the `CAP-INT-mcp-services` ID; the cli-tool bundle's generic `mcp` layer;
   widening the drift-reconciliation playbook beyond devkit-spec repositories (B2); a deprecation note for the removed
   `run_hook`; the `tests/e2e/smoke.sh` harness loop missing `exec` and `maintenance` (a test gap).
3. **No compression or rewriting**: each fix stays on the drifted lines; ADRs under docs/decisions/ are never edited.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
