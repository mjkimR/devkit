---
id: PLAN-orchestrate-fewer-limits
spec: SPEC-orchestrate-fewer-limits
---

# Technical Plan: `SPEC-orchestrate-fewer-limits` Recommendations instead of fixed limits in orchestrate

## 1. Constitution & Invariant Review

- `ADR-orchestrate-fewer-limits` supersedes named clauses of four decisions. `ADR-active-orchestrate-delegation` keeps
  active delegation, review timing and the absence of modes.
- `CAP-DIST-essential-bundle#one-stance-source` holds: both copies of the stance change together.
- `CAP-HARN-agent-guidance#orchestration-stance-as-base` holds: SDD limits win over the stance.

## 2. Architecture Overview & Impact

Guidance text only: `orchestration.md`, `skills/orchestrate/SKILL.md`, the coordination reference of `product-review` and
the bundle README.

- **Architecture, design, domain and operations**: unaffected; no structure, format, term or operator step changes.

## 6. Verification & Test Plan

- `test_orchestrate_skill.py` and `test_product_review_skill.py` pin each criterion.
- `just test-affected`, its e2e tier, lint and rules checks. `git diff` shows no change under `devkit_spec`.
