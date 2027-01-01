---
id: PLAN-docs-enrich-intent-interview
spec: SPEC-docs-enrich-intent-interview
---

# Technical Plan: `SPEC-docs-enrich-intent-interview` Ask about recurring choices during document enrichment

## 1. Constitution & Invariant Review

AC-01 through AC-05 add an optional exchange only after explicit invocation.
The existing focus, human evidence and edit rules in `CAP-DIST-essential-bundle` still apply.
No conflict with `ADR-essential-delegation-package`, architectural change or new invariant.
At handoff, section 2 traces existing decisions and section 4 reserves a group but neither
requires surfacing a priority when behavior is clear. Use that as the comparison in AC-01.

## 2. Architecture Overview & Impact

Keep instructions local so supplied evidence works without tooling or Adaptive.
No new dependencies, command output, screens, storage, domain model or operational change.

- Target Area: behavior/capabilities/distribution/
- Target Docs Blueprint: `PROP-docs-enrich-intent-interview-target` (Living Spec targets for this plan and reconcile.md)

## 3. Component & Interface Design

US-1 follows this conversation in the skill and both guides.

```text
Focus → verify decisions → rank open choices with fixes → ask → prune → challenge proposals
```

Ask “Should future imports keep valid rows or reject the entire file?” with costs and grounds.
Accept a different answer or a skip. The skill owns the exchange and the capability owns its guarantees.


### Planned Boundaries:
- `docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md`
- `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/`
- `bundles/devkit-essential/tests/integration/bundles/essential/`
- `bundles/devkit-essential/README.md`
- `guides/install/bundle-recommendations.md`

### Excluded Boundaries:
- `docs/direction/decisions/`

## 4. Storage & State Management

Track remaining groups, first-round count, skip scope and explicit terms in the conversation only.

## 5. Error Handling & Edge Cases

Hold blocked decisions until the missing passage is checked. Continue independent work.
Recheck separately authorized changes after a source changes.

## 6. Verification & Test Plan

Run `uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`.
Use the existing assert_rule helper for published guidance and walk AC-01 and AC-02 for focus and evidence,
AC-03 for ranking and question cost, AC-04 for response boundaries and AC-05 for edit safety.
Run `just lint-check`, `just check`, `just test-affected --base 1d047324daab57a95bceea972361b82f9daea37b`
and `uv run devkit rules check --ci --base main`. Reuse results only while checked inputs match.
