---
id: PLAN-active-work-owns-resolution
spec: SPEC-active-work-owns-resolution
---

# [PLAN-active-work-owns-resolution] Active work resolves boundaries.owns entries like RULE-proposal-boundaries

## 1. Constitution & Invariant Review

None. `CAP-DLV-proposal-planning#active-proposals` is reworded (decision by the user) to state the resolution; no ADR
changes. `ADR-blockers-overlay` records the old limit as a risk; its wording is a follow-up outside this scope.

## 2. Architecture Overview & Impact

- `devkit_spec.features.scope.services.active_work` (`_proposal_paths`) resolves each non-directory `boundaries.owns`
  entry over the candidate prefixes `""`, the namespace docs root `docs/packages/<name>/` (when the proposal's
  `namespace` names a registered namespace), `docs/`, `docs/packages/<name>/capabilities/`, `docs/capabilities/`.
  The first candidate that exists (file or directory) in the work's source tree decides: a file under `docs/` maps as
  `via=owns`; a directory or a path outside `docs/` contributes nothing. The blockers overlay reuses the mapping through
  `discover_work` unchanged.
- The registered namespaces are read once per discovery from the workspace's `[tool.docs]`
  (`devkit_docs.features.documents.repositories.config.read_docs_config`, an allowed edge to
  `devkit_docs.features.documents`); a malformed table yields no namespace root, so discovery never fails on it.
- **Why not import the rule's resolution**: it lives in `devkit_spec.features.governance.usecases.proposal_boundaries`
  as a private function over a `RuleContext` and the workspace filesystem. `scope` has no edge to
  `devkit_spec.features.governance`, a service may not import a use case, and active work must resolve in each
  branch's pinned tree (`InputPath`), not the checkout. The same order is implemented in `scope` instead; no new
  feature edge and no `.devkit/architecture.toml` change.
- Design, domain and operations: unaffected beyond `CAP-DLV-proposal-planning`; the change is a mapping rule of an
  existing provider with no persisted format, identity or code change.

## 3. Component & Interface Design

`_Holding` gains `docs_root: str = ""` (the proposal's namespace docs root, empty when none); `_checkout` and
`_branch` set it from a `namespace -> docs root` map built in `discover_work`. `_owned(holding, entry) -> str | None`
returns the resolved document path or `None`.

## 5. Error Handling & Edge Cases

Placeholders and illegal paths (`normalize` raising `EntrypointsPathError`) contribute nothing, as before. A bare entry
matching a repository directory resolves there first (the rule's order), so it contributes nothing.

## 6. Verification & Test Plan

- Regression: `packages/devkit-spec/tests/integration/features/scope/test_active_work.py` gains
  `test_owns_entries_resolve_like_proposal_boundaries` (AC-01, AC-02, AC-03) for checkout and `plan-*` sources; the
  existing summary test keeps AC-03's preserved behavior.
- Checks: `ruff`, `just check`, `just test-affected`, `uv run devkit sync --check`, `uv run devkit rules check`,
  `uv run devkit generated check`.
