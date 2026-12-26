---
id: PLAN-decision-scope-in-planning
spec: SPEC-decision-scope-in-planning
---

# Technical Plan: `SPEC-decision-scope-in-planning` Distinguish protected decisions from current design choices

## 1. Constitution & Invariant Review

No conflict. `ADR-planning-alternatives` §4 adds the comparison without changing authorization.
Read these originals alongside the full scenarios of `SPEC-decision-scope-in-planning` §4.

- AC-01 and AC-02 — `ADR-human-decision-authority` §4, `CAP-DOCS-documentation-ownership#evidence-for-applicability` and `CAP-DOCS-documentation-ownership#temporary-exceptions`.
- AC-03 — `CAP-DOCS-documentation-ownership#derived-consequences`, `CAP-DOCS-documentation-ownership#package-discretion`, `CAP-DOCS-documentation-ownership#unresolved-authority` and `CAP-HARN-agent-guidance#unresolved-reading`.
- AC-04 — `ADR-decision-context` §4, `CAP-HARN-agent-guidance#assigned-readings` and `CAP-HARN-agent-guidance#no-assumed-isolation`.
- AC-05 — `ADR-direct-scout-discovery`, `ADR-sdd-delegation-depth`, `ADR-decision-context` and `ADR-bidirectional-planning-criticism` §4 each, `CAP-DLV-proposal-planning#moonshot-brief`.
- AC-06 — `CAP-DLV-delivery-workflows#change-compared-with-the-human-decision` and `CAP-DLV-delivery-workflows#declared-supersession-severity`.

## 2. Architecture Overview & Impact

US-1 and US-3 share one comparison in the settled decisions context. Point Planning to it before
elimination and both reviews to it before any unchanged-effect exit. This catches a bare veto
without requiring an inventory of every rule. US-2 uses the existing proposal scenario and
developer payload to separate the current constraint from the person's decision.
Add the three guidance rules with the contract tests so markers resolve immediately.

The handoff at f780a569 still has two early exits and preserves criteria separately from notes.
Use `tests/support/spec_support/bundle_text.py#raw`, both existing test modules’ `_section` readers,
`features/proposals/services/body.py#carry_proposal_body` and `features/proposals/usecases/specs.py#spec_files`
in devkit-development for rendered text and real transfer. Add no parser, format or dependency.

- Design — `DESIGN-proposal-handoff` still describes the same classifier. Test transfer outside notes.
- Domain — `DOMAIN-delivery-relationships` keeps scenario identity. Check ID continuity through task links.
- Operations — `CAP-HARN-agent-guidance#unresolved-reading` retains caller and Host recovery. Replay missing evidence.
- Architecture — `ARCH-04-delivery-strategy` §§4–5 still governs gates and nesting. Roles and ownership in
  `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-1-containers` and `ARCH-05-2-components` remain unchanged.

## 6. Verification & Test Plan

- AC-01, AC-02, AC-03 — check Planning routing and shared comparison in the settled decisions tests.
  Replay both chain lengths, scope, exceptions and evidence gaps in cases.md.
- AC-04 — verify body carry through rendering. Give a fresh developer the transferred exercise Unit,
  sources and standalone brief. Record extra inputs, source reads, simulated edit and follow-up checks.
  Exclude contaminated attempts. Check stripped execution limits, stale sources and cumulative edits.
- AC-05 — inspect deployed discovery, delegation and Planning routes. Check bundle budgets, role links and
  entry exceptions. Compare with initial sync and Planning measurements.
- AC-06 — freeze cases and expected judgments separately before either simulated review. Use fresh
  independent judgments at Planning and after handoff. Compare each verdict against the key and report
  exclusions, missed protections, other errors and controls separately. Include review fixes.
- Run `uv run devkit sync --check`, `uv run devkit rules check --ci --base main`, lint, types and
  `just test-affected --base main`. Run any selected deferred E2E. Reuse unchanged evidence only.
