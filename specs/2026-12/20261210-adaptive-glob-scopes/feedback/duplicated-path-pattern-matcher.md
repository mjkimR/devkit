---
id: FB-duplicated-path-pattern-matcher
title: The path pattern dialect of devkit rules is reimplemented in devkit-adaptive
scope: repo
kind: suggestion
category: other
target: packages/devkit/src/devkit_agt/features/rules/models/settings.py
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-10
---

# [FB-duplicated-path-pattern-matcher] The path pattern dialect of devkit rules is reimplemented in devkit-adaptive

Nature: duplicated implementation of one documented dialect across two packages.

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `validate_pattern` and `match_path` live in `devkit_agt.features.rules.models.settings`.
  `devkit-adaptive` does not depend on `devkit-agt`, so `SPEC-adaptive-glob-scopes` reimplemented the same dialect in
  `devkit_adaptive/utils/patterns.py` and documents it as "the rule settings override `path` dialect".
- **Proposed Procedure**: Move the dialect (validation and segment matching) to a foundation module both packages
  already depend on, such as `devkit_core.core`, and have the rules engine and `devkit-adaptive` import it; keep the
  adaptive-only additions (unclosed `[` refusal, trailing `/`, overlap) in `devkit-adaptive`.
- **Expected Benefit**: One implementation of the dialect; a later change of the rules dialect cannot drift from the
  adaptive boundary patterns.
- **Cost & Risk**: A cross-package move touching the rules engine and its tests; the unclosed `[` difference must be
  kept or adopted by rules deliberately.
- **Attempted**: Hypothesis; not attempted, because moving the rules matcher was a non-goal of the spec.

## Diagnostic Details

- **Reproduction**: not applicable (design observation).
- **Expected / Actual**: Expected one shared matcher; actual two implementations with matching tests.
- **Versions**: devkit-adaptive 0.1.7, devkit-agt at the same workspace revision.
- **Conditions**: `devkit-adaptive` dependencies are devkit-core, devkit-docs, devkit-dist and devkit-advisory.
- **Workarounds Attempted**: The adaptive copy follows the rules code segment by segment and cites it in its
  docstring.
- **Related Assets**: `CAP-DLV-adaptive-kernel#glob-scope`, `DESIGN-adaptive-extension-schema`.

## Evidence

```text
packages/devkit-adaptive/pyproject.toml dependencies: devkit-core, devkit-docs, devkit-advisory, devkit-dist
packages/devkit-adaptive/src/devkit_adaptive/utils/patterns.py: _match mirrors match_path of the rules settings module
```

## Disposition

- **Disposition (dismissed)**: feedback triage: no drift between the two matchers has been observed,
  and the cross-package move would have to settle the rules engine's unclosed `[` handling. Reopen on an observed
  divergence or a third copy.
