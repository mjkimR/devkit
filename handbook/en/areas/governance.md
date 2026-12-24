---
sources:
  CAP-GOV-evaluation-lifecycle: d8dbaa871872b092d3251d2383eb360ddd603e63
  CAP-GOV-rule-authoring: 8cefb750f6c88327cd797b8b9fb6df939a427481
  CAP-GOV-rules-engine: 2857691e86c95133c42787f13a37e97c7b139c60
  CAP-GOV-spec-rules: bb7fc28bb358debab053a40df2f16a57279a42e3
  UC-adopt-in-an-existing-repository: 3ffd322a9667feedb2acf07b9a8ce31e12c09dc0
  UC-keep-the-living-spec-consistent: 049e946bbce1217af398f750a93075f3be7e678e
  UC-resolve-stale-activity-branches: b19fb4071f1680f2fa080aab2b6f4b7a7d22741c
title: Governance rules
---

# Governance rules

<!-- handbook:provenance -->
> Snapshot of devkit `v0.3.0` at source commit `16248adfb316`, generated 2026-12-24. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Run `uv run devkit rules check` for the workspace or add paths to focus on a change. The engine supplies built-in checks for links, file length, credentials, unwanted artifacts and documented CLI calls. `devkit sync` deploys more governance rules from the bundles you select.

## Choose a check

| Goal | Command |
| --- | --- |
| Check a directory | `uv run devkit rules check docs/` |
| Inspect a finding and its settings | `uv run devkit rules explain RULE-markdown-link` |
| Preview repairs | `uv run devkit rules fix --dry-run docs/` |
| Apply repairs and recheck once | `uv run devkit rules fix docs/` |
| Check the index before a commit | `uv run devkit rules check --staged` |
| Check committed changes from the merge base | `uv run devkit rules check --ci --base origin/main` |
| Review repository health | `uv run devkit rules check -p hygiene` |

Named files can include Git-ignored files. Directory scans skip ignored files. Rules that declare input patterns can be skipped when no target or snapshot change matches. For a failed fix, inspect the remaining files because writes are not rolled back.

## Read the result

Look for `[VIOLATION]` lines or use `--format json`. An error blocks the check. A `notice` finding remains informational even under `--strict`. A `[RULE_OMITTED]` line tells you why a check did not apply. If the summary shows `rules=0`, no active rule judged the files.

The `docs` and `development` core presets provide eleven document rules and five lifecycle rules respectively. `RULE-capability-rule-ids` detects invalid or duplicate rule IDs within one capability. `RULE-document-reference` checks citations against those IDs. See [Keep the Living Spec consistent](../journeys/keep-the-living-spec-consistent.md) for examples.

If the project defaults to `adaptive-dev`, existing SDD units still follow their lifecycle rules. Queued neutral requests and Adaptive workspaces keep the shared checks on identity, namespaces and references but skip the formal lifecycle checks. If a record has conflicting ownership markers, the check reports the conflict. If `RULE-spec-lifecycle` flags a deleted proposal, check the handoff to its replacement spec or the retirement evidence in the deletion commit. Preserve each `Devkit-Retirement` trailer when squashing commits.

## Tune policy and write rules

Choose the rule phase in `.devkit/config.toml`. The default `linter` phase runs in [commit gates](gate.md) and CI snapshots. To [adopt devkit gradually](../journeys/adopt-in-an-existing-repository.md), move a noisy rule to `hygiene` under `[rules.phase_overrides]` and remove the override once the backlog clears.

A workspace-wide hygiene check also runs installed extensions. These can flag [idle branches](../journeys/resolve-stale-activity-branches.md), stale decision traces and volatile remarks. Review each signal before acting.

For a custom rule, keep `rule.py`, `guide.md` and `tests/` together. Read files through `ctx.cache` and restrict findings to targets. Two authoring commands have their own help outside the main command list. Use `uv run devkit rules phases` to compare default and effective phases, and `uv run devkit rules test RULE-markdown-link` to run one rule’s tests.

## Sources

- [CAP-GOV-evaluation-lifecycle](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/governance/CAP-GOV-evaluation-lifecycle.md)
- [CAP-GOV-rule-authoring](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/governance/CAP-GOV-rule-authoring.md)
- [CAP-GOV-rules-engine](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/governance/CAP-GOV-rules-engine.md)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/governance/CAP-GOV-spec-rules.md)
- [UC-adopt-in-an-existing-repository](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/usecases/harness/UC-adopt-in-an-existing-repository.md)
- [UC-keep-the-living-spec-consistent](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/usecases/governance/UC-keep-the-living-spec-consistent.md)
- [UC-resolve-stale-activity-branches](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/usecases/delivery/UC-resolve-stale-activity-branches.md)
- [Rules reference](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/development/reference/rules.md)
