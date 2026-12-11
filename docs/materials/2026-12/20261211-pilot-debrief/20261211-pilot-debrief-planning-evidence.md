# Planning evidence (turn 1, worktree HEAD ca85c16d1)

Scout conclusions with the evidence they rest on; recorded in historical Git `ba9fbd171c0735f4be51b49d75bc2dd3b6ad717f:docs/proposals/PROP-pilot-debrief/envelopes/scout-01.yaml` and `scout-02.yaml`.

## Catalog bundle precedent

- Layout: `packages/devkit-catalog/src/devkit_catalog/<module>/__init__.py` (empty) and `<module>/bundle/bundle.toml`
  (`schema`, `name`, `version`, `default_preset = "core"`, one `[[assets]]` skill with `invocation = "user"`,
  `[presets.core]`); entry point in `packages/devkit-catalog/pyproject.toml:10-17`; no precedent manifest sets
  `context_prerequisite` or `auto_select`.
- Skill frontmatter holds `name` and `description`; the body opens with the explicit-only guard
  ("Run only when the user explicitly invokes this entry.").
- Each user-invoked delivery bundle has its own CAP-DLV document and use case (`CAP-DLV-design-exploration`,
  `UC-explore-a-design-problem`; `CAP-DLV-deep-research`).
- Other files listing catalog bundles: `.devkit/architecture.toml:196` (`data_roots`),
  `docs/architecture/ARCH-05-2-components.md:79-97`, `guides/install/bundle-recommendations.md:40-47`,
  `packages/devkit-catalog/README.md:7-15`; `scripts/releases/pending.json` lists manifests per release (whether
  regenerated automatically is unverified; left to the release scripts).
- Tests: `tests/integration/bundles/test_bundles.py` is generic (entry point, version, no auto-select, every
  manifest registered); per-bundle tests assert the exact managed file set and user-only projection
  (`test_design_explore.py:28-64`); `tests/e2e/bundles/<module>/test_installed_consumer.py` exists per precedent;
  `test_role_worker_source.py:15-26` enumerates delegating skills (not needed: PD-4 keeps the skill inline).
- Projection: `CAP-DIST-agent-projections.md:55-61` holds (Claude `disable-model-invocation: true`; `.agents/skills`
  `policy.allow_implicit_invocation: false`).
- The spec-feedback citation `SKILL.md:15-27` does not state "intentionally lightweight"; corrected in the proposal.

## Feedback ecosystem

- `spec-feedback` records one observation per file by hand from `references/template.md`, dedupes with
  `devkit docs search --kind feedback`, validates with `devkit rules check`; a user-requested session sweep
  covers the whole session regardless of `FEEDBACK_POLICY` (`references/sweep.md:7-26`).
- devkit-adaptive has no feedback or retrospective channel; devkit-catalog cannot assume devkit-spec is installed.
- "Retrospective lifecycle artifacts" in `docs/decisions/2026-11/20261102-adaptive-development-and-research.md:149,446`
  means after-the-fact Units during baseline adoption, not session debriefs (corrected by challenger-01 finding 7);
  the no-lifecycle-artifact rule rests on the proposal's own drivers.
- `.devkit/transient/` is ignored through `.devkit/.gitignore:4` once devkit sync seeds it; deep-research writes
  collision-free run directories under `.devkit/transient/deep-research/`, verifies ignore state, leaves earlier
  runs in place and never stages them (`CAP-DLV-deep-research.md:63,94,196,198`).
- `devkit docs remarks` stores situational facts about current behavior, not session logs: not a fit.

## Host transcripts

- Claude Code documents `~/.claude/projects/<project>/<session>.jsonl` as application data, plaintext, 30-day
  cleanup by default, no schema; compaction retention is undocumented; only hooks receive `transcript_path`
  (https://code.claude.com/docs/en/claude-directory, https://code.claude.com/docs/en/hooks).
- Codex documents only `history.jsonl`; session rollout files and their format are known from issues and third-party
  sources and change quickly (https://learn.chatgpt.com/docs/config-file/config-advanced).
- Repository precedent keeps transcript content out of host observation records
  (`CAP-HOST-lifecycle-observation.md:142`) and out of retained evidence (host-smoke material).

## Parallel proposals

- `PROP-essential-package` owns `packages/devkit-catalog/` and edits the same `pyproject.toml` entry-point block and
  README table (retiring `maintenance`) and renames docs role keys; expect line conflicts settled at integration.
  Pilot-debrief delegates to no role, so the role rename does not affect it. Both also edit the catalog bundle set
  asserted at `tests/e2e/smoke.sh:226`.
- Probe: `git check-ignore -v .devkit/transient/pilot-debrief/run-1/observations.md` matches `.devkit/.gitignore:4`
  before the directory exists.
- `PROP-dispatch-package` and `PROP-dist-global-scope` exclude devkit-catalog; `PROP-review-plan-completeness`
  touches no file this proposal changes.
