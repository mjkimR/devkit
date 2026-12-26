---
id: PLAN-orchestration-intent
spec: SPEC-orchestration-intent
---

# Technical Plan: `SPEC-orchestration-intent` Settle the two delegation choices once for every agent

## 1. Constitution & Invariant Review

None. Both records restate decisions in force (`ADR-adaptive-host-discretion`, `ADR-active-orchestrate-delegation`,
`ADR-orchestrate-fewer-limits`) and follow the form of `ADR-intent-records`. No ADR or rule changes.

## 2. Architecture Overview & Impact

| Component | Change | Criteria |
| --- | --- | --- |
| `docs/direction/intents/delivery/adaptive-delegation.md`, `docs/direction/intents/distribution/explicit-delegation.md` | New, copied from `target-docs.md` | AC-01, AC-02 |
| `CAP-DLV-adaptive-development`, `CAP-DIST-essential-bundle` | One adoption block each in "Choice scope", after the `delegation` declaration | AC-01, AC-02 |
| `docs/README.md` | One directory row after the `behavior/` rows | AC-01 |
| `test_adaptive_dev_kernel.py` | One assertion in `test_the_host_chooses_any_orchestration` | AC-03 |

No code, dependency, persisted format, identity derivation or code is added. The records take their keys from their
paths, as `DESIGN-choice-identity` describes.

| Responsibility | Unaffected reason |
| --- | --- |
| Architecture | `ARCH-04-2-delivery-policy` line 51 is the only normative line on these choices. It cites `ADR-adaptive-host-discretion` and stays true |
| Design | The lookup reads both records without a source change |
| Domain | No term, identity or lifecycle changes; the glossary defines the Intent record |
| Operations | No operator step or symptom changes |

## 6. Verification & Test Plan

- AC-01: compare each record file with its fenced text in `target-docs.md`, byte for byte, and each statement with its source.
- AC-02: the three lookups of the scenario, run once on the final files. No permanent test covers them, by decision of Planning.
- AC-03: run the test on the source. Then copy the package's bundle and test below `.devkit/transient/probe/`, remove the
  sentence from the copy and run the copied test, which must fail on the added assertion.
- AC-04: `git diff --stat` against the base shows no path under a `src/` directory, `bundles/`, `extensions/` or
  `docs/decisions/records/`, and the capability diffs hold only the adoption blocks.
- Repository checks: `just lint-check`, `just check`, `just test-affected`, `devkit rules check --ci`,
  `devkit sync --check`, `devkit generated check` and `git diff --check`.
