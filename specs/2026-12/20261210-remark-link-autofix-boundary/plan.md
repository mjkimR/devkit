---
id: PLAN-remark-link-autofix-boundary
spec: SPEC-remark-link-autofix-boundary
---

# [PLAN-remark-link-autofix-boundary] Remark-aware markdown link autofix

## 1. Constitution & Invariant Review

None. The change aligns `RULE-markdown-link` with `ADR-volatile-remark-store` and
`CAP-DOCS-volatile-remarks#authored-resolution`. `ARCH-05-2-components` keeps the remark store with
`devkit_docs.features.remarks`; devkit-agt gains no package or feature edge (`.devkit/architecture.toml` unchanged)
and holds only a read-side copy of the path rule checked by a devkit-docs test, which follows the existing
devkit-docs dependency on devkit-agt (`SPEC-remark-link-autofix-boundary` D3).

## 2. Architecture Overview & Impact

- `devkit_agt.features.rules.services.builtins.markdown_link.rule` (AC-01, AC-02, AC-03):
  - `in_remark_store(relative: str) -> bool`: a module-level copy of the devkit-docs path rule (everything under
    `docs/remarks/` and `docs/packages/<name>/remarks/`), same split-on-`/` logic, so both trailing-slash forms agree.
  - `BrokenLink` gains `in_remark_store: bool`, computed once per linking file from the on-disk workspace-relative
    path the fix would write: the file resolved (symlinks followed, as `WorkspaceCache.write_text` does), then each
    name spelled as on disk by `devkit_agt.features.rules.services.targets._on_disk` (case and Unicode form), then
    made relative to the resolved workspace root. A path outside the root counts as no store.
  - `check`: a remark finding gets `fixable=False` and the remediation "Edit the remark by hand in the change that
    broke the link (devkit never rewrites remark files): update path to '<candidate>'", or "...: verify relative path
    '<path>' exists" without a unique candidate.
  - `fix`: repairs only links with a candidate whose file is not in a remark store, so check and fix share one
    predicate (`BrokenLink.repairable`). Existence checks are unchanged: a remark file stays a valid link target.
- Choice: reuse `_on_disk` from the same feature's `services.targets` instead of a second spelling routine, because
  it already defines "spelled as on disk" for rule targets; it is a same-feature, same-layer import.
- Living Spec impact (blueprint `PROP-remark-link-autofix-boundary-target`): `CAP-DOCS-volatile-remarks`
  (authored-resolution drops `[partial]` and its Limit; the Out-of-Scope line on `RULE-markdown-link`),
  `docs/development/reference/rules.md` (`RULE-markdown-link` row) and the rule's `guide.md` (Remediation,
  Exceptions). Design, domain and operations documents are unaffected: `docs/architecture/` searched for "remark",
  "markdown_link", "markdown-link" and "in_remark_store"; the only normative lines give the remark store to
  devkit-docs and list entry-point groups, both unchanged. No persisted format, identity, ordering or code is added.

## 5. Error Handling & Edge Cases

- A remark file reached through a symlinked directory (`notes -> docs/remarks`) or named in another letter case is
  recognized by its on-disk path (AC-03); a symlinked Markdown file is already checked at its target.
- A path that fails to resolve (`OSError`, `RuntimeError`) is not treated as a store; the fix then also cannot write
  it, so no remark is rewritten.
- Near misses (`docs/remarksx/`, `docs/capabilities/remarks/`, `specs/remarks/`) stay ordinary files.
- Without devkit-docs installed, devkit-agt still skips fixes under the two store paths (spec Risks).

## 6. Verification & Test Plan

- Red then Green, `packages/devkit/src/devkit_agt/features/rules/services/builtins/markdown_link/tests/test_rule.py`:
  an engine test (`evaluate(..., fix=True)`) with root and namespace remark files and an ordinary document, carrying
  `@pytest.mark.contract("CAP-DOCS-volatile-remarks#authored-resolution")` (AC-01, AC-02); a remediation test without
  a candidate (AC-02); a symlinked-directory target and a case-variant target, the latter skipped on a
  case-sensitive file system (AC-03).
- Parity test `packages/devkit-docs/tests/unit/features/documents/test_remark_store_parity.py` (AC-04).
- AC-05: `uv run devkit rules check`, `uv run devkit docs show CAP-DOCS-volatile-remarks#authored-resolution`.
- `uv run ruff check`, `uv run pyright` on touched packages, `uv run devkit generated check`, `just test-affected`.
