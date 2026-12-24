---
id: ADR-verify-loosened-checks
title: Verify and name loosened checks in review
summary: "For changes that pass by loosening a check, we have the reviewer verify the reason and name the change at every effort, to keep each loosening visible before integration, accepting that a low-effort author reviews their own."
status: accepted
created_at: 2026-12-24
proposal: SPEC-bugfix-cause-and-check-loosening
---

# [ADR-verify-loosened-checks] Verify and name loosened checks in review

## 1. Context & Problem Statement

`spec-review` forbids weakening tests and acceptance criteria. A change can also pass by raising a limit, adding an
exclusion, disabling a rule or suppressing a finding, and neither review contract mentions these.

## 2. Decision Drivers

- Keep each loosening visible to the person who accepts the change.
- Allow a loosening with a sound reason.
- Hold at every effort, including `low`, where the author reviews.

## 3. Considered Options

- Keep the test and criteria rule alone. Other loosened checks stay unmentioned.
- Forbid loosening. It blocks legitimate limits and exclusions.
- Require an independent reviewer for each loosening. It overrides the `low` effort self-review for a small edit.
- Verify the reason and name the change in the return (selected). At `low` effort the author still judges the reason.

## 4. Decision Outcome

- An SDD review verifies and names each loosened check, and an unverified reason is a finding. →
  `CAP-DLV-delivery-workflows#loosened-checks-verified` (MUST).
- The adaptive reviewer does the same. → `CAP-DLV-adaptive-development#loosened-checks-verified` (MUST).

## 5. Consequences

The review summary grows by one line when a check is loosened. The reviewer decides what counts as a loosening beyond
the listed forms.

## 6. Confirmation

`packages/devkit-development/tests/integration/bundles/spec/test_loosened_check_guidance.py` checks the guidance. Agent
compliance is Review only.
