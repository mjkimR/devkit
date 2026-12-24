---
id: PLAN-bugfix-cause-and-check-loosening
spec: SPEC-bugfix-cause-and-check-loosening
---

# Technical Plan: `SPEC-bugfix-cause-and-check-loosening` Confirm bugfix causes and verify loosened checks

## 1. Constitution & Invariant Review

No accepted ADR conflicts. `ADR-review-loop` keeps its roles, rounds and severities. The change adds lasting rules, so
ADR-bugfix-cause-before-fix and ADR-verify-loosened-checks (new in this spec) record the choices. The bundle text cites no repository
document.

## 2. Architecture Overview & Impact

- Bundle guidance of `devkit-development` only: two workflow bodies, the `fix-verify` section, `spec-review` and the
  adaptive `reviewer` role. Stage definitions, envelopes and code stay unchanged.
- The cause rule sits beside **Red before Green**, which both workflows already state. `fix-verify` readers open only
  their own section, so it points to the rule.
- `docs/architecture/` describes no bugfix or review procedure, so it is unaffected. Domain, design and operations are
  unaffected: no identity, format or operator step changes.

## 3. Component & Interface Design

| Asset | Statement |
| --- | --- |
| `workflows/sdd-spec-bugfix.md`, `workflows/sdd-session-bugfix.md` | **Cause before fix** |
| `skills/spec-specify/references/bugfix.md` | Pointer in `fix-verify` |
| `skills/spec-review/SKILL.md` | Loosened checks, in Step 3 |
| `skills/spec/references/lens-fan-out.md` | Carry a named loosening into the merged return |
| `adaptive/roles/reviewer.md` | Loosened checks, in Procedure |

## 6. Verification & Test Plan

- Guidance tests for AC-01 to AC-04, marked with the capability rules they check.
- `just lint-check`, `just check`, `just test-affected` and `uv run devkit rules check`.
- Tests of the text do not establish agent compliance; that stays review only.
