---
id: PLAN-dedup-feedback-fixes
spec: SPEC-dedup-feedback-fixes
---

# Technical Plan: `SPEC-dedup-feedback-fixes` Resolve the bundle-guidance-dedup feedback

## 1. Constitution & Invariant Review

No ADR is needed. Item 1 widens which records the existing `OVERRIDE_ORPHANED` warning names
(`CAP-DIST-workspace-ownership` §3) and keeps its code, level and exit-code behavior, as `ARCH-08-1-agent-output` and
`CAP-ADV-agent-advisory-protocol` require of a warning. No feature edge changes: item 1 stays inside the
`distribution` feature of `devkit-dist`, item 2 inside the `governance` feature of `devkit-docs`.

## 2. Architecture Overview & Impact

- Target area: `packages/devkit-dist/src/devkit_dist/features/distribution/` (services `overrides.py`, use cases
  `sync.py` and `override_commands.py`); `packages/devkit-docs/src/devkit_docs/features/governance/usecases/`
  (`document_summary.py`, `steering_documents.py`); root `README.md`.
- Living Spec: `CAP-DIST-workspace-ownership` §3, `DOMAIN-override-lifecycle`, the distribution reference row of
  `OVERRIDE_ORPHANED`, `CAP-GOV-spec-rules` (the `related` sentence).

### Decisions (by: worker, inside the agreed intent)

1. **A warning, not an error, and the existing code**: `CAP-DIST-workspace-ownership` §3 already treats a kept
   record whose override no longer applies as an `OVERRIDE_ORPHANED` warning that changes no exit code except under
   `--strict`, and sync never refuses because of an orphaned override. A moved asset is the same situation for the
   project (the adaptation stopped applying, the files stay, the project decides), so it joins that warning. The
   feedback proposes the same. A new code would split one remediation across two advisories.
2. **Orphaned means the recorded path is gone**: an override applies by bundle-relative path, so a record is orphaned
   when no installed bundle ships its asset, or when the installed asset's primary path differs from the recorded
   `relative_path`. A kind change that keeps the path keeps the override applying, so it is not orphaned; the
   receipt then refreshes the record's kind.
3. **Carrying the moved record**: `_carried_overrides` keeps the previous record of an installed asset with no
   override at its current path while files remain under the record's own path (`record_overridden`), as it does for
   removed assets. A carried record of an undeployed asset that has override files at its current path is refreshed
   to the asset's current kind and path, so it is never reported as moved.
4. **Message names the change**: the warning keeps one message listing every orphan; a moved orphan adds
   `(<old kind> <old path> is now <new kind> <new path>)`. The prefix becomes `overrides no longer apply, no installed
   bundle ships their assets at the recorded path: `.
5. **Remediation**: `override remove <bundle>:<asset>` for a moved record deletes every file under the recorded
   override path and its baseline (as for a removed asset), and its sync drops the record; `what_to_report` already
   names re-creating with `override create`. `override diff` and `override accept` refuse a moved record with
   `SELECTION_INVALID`, as they refuse a removed asset's record: it has no applying override to compare or rebaseline. `override list` reports no current upstream digest for an orphaned
   record, so `drift_detected` is `false`.
6. **Rules `related`**: both rules drop `related` (empty tuple). No other bundle instruction holds judgment for these
   checks beyond their guides; `living-spec-writing` keeps a one-line essence pointing to `devkit rules explain`.

## 3. Component & Interface Design

```python
# services/installation/overrides.py
def moved(bundle: Bundle, asset: Asset, record: OverrideRecord) -> bool: ...   # record path != primary_path
def orphaned_overrides(bundles, overrides, *, skip=()) -> list[tuple[str, str, OverrideRecord]]  # gone or moved
def orphaned_advisory(orphans, bundles) -> OverrideOrphanedNotice  # installed bundles; moved entries name the change
```

Example `devkit sync` text output for AC-01:

```text
[WARN]   (OVERRIDE_ORPHANED) overrides no longer apply, no installed bundle ships their assets at the recorded path: a:snap (instruction instructions/snap.md is now playbook playbooks/snap.md)
[ACTION] CONTINUE — The operation succeeded; do not retry or undo it. Tell the user ([REPORT] when present); run [FIX] only when they ask.
[TARGET] .devkit/overrides/a/instructions/snap.md
[FIX]    uv run devkit override list
[REPORT] These overrides no longer apply; whether to re-create each one under the asset's current bundle with `override create` and copy the edits over, or to drop it (`override remove` while its bundle is installed, else delete its files)
[DETAIL] uv run devkit override remove a:snap
```

## 4. Error Handling & Edge Cases

- Both the old and the new path overridden: the asset's override at its current path is tracked and the old record is
  replaced, as today (records are keyed by asset ID); the old files are not reported. Rare, and outside the feedback.
- A bundle that fails to load is still skipped.

## 5. Verification & Test Plan

- `uv run pytest packages/devkit-dist/tests/integration/features/distribution/test_override_orphaned.py
  packages/devkit-dist/tests/integration/features/distribution/test_subagent_move.py` (AC-01 to AC-04).
- `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_rule_guide_ownership.py` (AC-05).
- `just lint-check`, `just check`, `just test-affected`, `uv run devkit rules check`, `uv run devkit sync --check`,
  `git diff --check`.
