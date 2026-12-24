---
id: PLAN-bugfix-origin-outside-boundary
spec: SPEC-bugfix-origin-outside-boundary
---

# Technical Plan: `SPEC-bugfix-origin-outside-boundary` Route a bugfix origin outside the boundary

## 1. Constitution & Invariant Review

`ADR-bugfix-cause-before-fix` and `ADR-verify-loosened-checks` stay in force. The routes already exist: the scope
extension, the `characterize` return and the problem for the Host. This change names them where the conflict arises and
adds one form to a list the second ADR leaves open, so it needs no new ADR.

## 2. Architecture Overview & Impact

- Bundle guidance of `devkit-development` only. Stage definitions, envelopes, write tiers and code stay unchanged.
- `docs/architecture/`, domain, design and operations are unaffected: no structure, identity, format or operator step
  changes.

## 3. Component & Interface Design

| Asset | Statement |
| --- | --- |
| `skills/spec-specify/references/bugfix.md` | Routes for an origin outside `_Boundary:`, in `fix-verify` |
| `skills/spec-review/SKILL.md`, `adaptive/roles/reviewer.md` | Tests as a form of loosened check |

`CAP-DLV-delivery-workflows` is near its size limit, so the existing rules are extended and none is added.

## 6. Verification & Test Plan

- Guidance tests for AC-01 to AC-03, marked with the capability rules they check.
- `just lint-check`, `just check`, `just test-affected` and `uv run devkit rules check`.
- Tests of the text do not establish agent compliance; that stays review only.
