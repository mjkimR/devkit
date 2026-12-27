---
id: ADR-viewer-contract-evidence
title: "Check optional viewer test links through Vitest and CI"
summary: "For viewer tests, we collect optional literal tags under strict Vitest validation and check their targets in CI to catch stale links, accepting a declared tag list and an extra collection."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-vitest-rule-tags
  - ADR-opt-in-vitest-contract-tags
---

# [ADR-viewer-contract-evidence] Check optional viewer test links through Vitest and CI

## 1. Context & Problem Statement

The user chose native literal tags under `strictTags` and a custom reporter over Vitest runtime collection.
This exposes inherited tags, modes and expected failures without running test bodies. The JSON listing omits
tags, modes and skipped tests. An optional tag can go stale even when its name remains declared in Vitest. The CI viewer job already has the toolchain for a
full check.

## 2. Decision Drivers

- Catch undeclared rule IDs early in the suite, as strict validation does for pytest markers.
- The writer reads Vitest's own collected tree, never test source text.
- No test body runs and no result is read (`ADR-collected-rule-evidence`).
- Least extra code in tests.

- A present tag that does not resolve fails CI; an absent tag never does (no coverage duty).
- The check uses devkit's own resolution, never a second parser of rule IDs.
- No new command surface for one repository's CI.
- The job that runs it has Node and the frontend dependencies, so the source is never unavailable there.

## 3. Considered Options

### Vitest rule IDs as strict literal tags (ADR-vitest-rule-tags)

| Option | Early failure | Cost |
| --- | --- | --- |
| A. Literal `tags` declared in `test.tags` under `strictTags`, read by a reporter over a runtime collect (selected) | An undeclared tag fails its file in every `vitest run` | A declared rule-ID list in the Vitest configuration |
| B. A helper wrapping `it`/`describe` that records IDs | Only when the helper validates | Every test changes form; parametrized tables need care |
| C. `meta` with an augmented `TaskMeta` | None until devkit validates | Runtime only, type augmentation |
| D. Rule IDs in test titles | None | Titles change; parsing text |

### Opt-in Vitest contract tags checked in CI (ADR-opt-in-vitest-contract-tags)

| Option | Drivers | Cost |
| --- | --- | --- |
| A. The `viewer` job syncs the full workspace (`just init`) and runs `devkit docs evidence` under `--strict` after `just viewer install` (selected) | All | The `viewer` job installs every package and collects the pytest suite |
| B. A `--source NAME` option to collect only the named sources, run in the slim `viewer` environment plus `devkit-docs` | Validation without pytest | New CLI surface and a status meaning that depends on the option |
| C. Node and `just viewer install` in the `workspace` job | All | Node on both runners of the matrix |
| D. A Node script comparing the tag list with rule slugs in the Markdown | Fast | A second rule-ID parser that misses aliases and the canonical resolution |

## 4. Decision Outcome

### Tag collection

- Strict tags catch undeclared IDs in the suite. A reporter reads the collected tree without running test
  bodies. (ADR-vitest-rule-tags)
- The viewer's Vitest configuration declares every rule-ID tag in `test.tags` and keeps `strictTags` on.
  (ADR-vitest-rule-tags) → `CAP-VIEW-repository-viewer#frontend-contract-tags`
- The viewer's writer is a custom Vitest reporter run over a runtime collection that runs no test body; it
  writes the contract index format with node `<file relative to DEVKIT_WORKSPACE_ROOT>::<full test name>`,
  `reason` `skip` for `skip` and `todo`, `xfail` for `fails`, and `conditional` `false`; a collected test in
  `only` mode makes it exit non-zero, because a focused test skips its siblings and `allowOnly` differs between
  local runs and CI. (ADR-vitest-rule-tags) → `CAP-VIEW-repository-viewer#frontend-evidence-source`
- The repository declares the viewer source in `[tool.docs.evidence]` with `scripts/viewer.sh` as its command
  and `just viewer install` as its `setup` hint. (ADR-vitest-rule-tags)
- Development confirms with a probe that a rule-ID tag passes Vitest's tag-name check and that the chosen
  runtime collect invocation gives the reporter the collected tree; if no `vitest` CLI invocation does, the
  reporter runs through Vitest's Node API with the same contract. (ADR-vitest-rule-tags)

### Optional links and CI

- We chose this option because a strict report fails on any unresolved or out-of-scope key and on an unavailable
  source (present-tag driver), resolves through devkit (resolution driver), adds no command (surface driver) and
  runs where Node already is (toolchain driver). (ADR-opt-in-vitest-contract-tags)
- Viewer tests may name rules with literal tags on a test or an enclosing `describe`. Only tags containing `#`
  denote rule IDs. Tests can omit them. (ADR-opt-in-vitest-contract-tags) →
  `CAP-VIEW-repository-viewer#frontend-contract-tags`
- The CI `viewer` job syncs the full workspace environment and, after `just viewer install`, runs `devkit docs
  evidence` over its default selection under `--strict`. (ADR-opt-in-vitest-contract-tags) →
  `CAP-VIEW-repository-viewer#contract-tags-in-ci`
- The choice retained the 32 tags present at adoption; removing a tag is an ordinary change of its test.
  (ADR-opt-in-vitest-contract-tags)

## 5. Consequences

- Good: an undeclared or mistyped rule-ID tag fails `just viewer test` and the CI viewer job.
- Good: `describe`-level tags cover a block of tests once.
- Bad: a declared tag that does not resolve (a renamed rule) passes `vitest run` and triggers a warning in
  `devkit docs evidence`. Strict mode fails on that warning.
- Bad: `skipIf` and `runIf` are evaluated at collection into `skip`, so a tagged test using them is counted or
  excluded by the host's condition, unlike a pytest `skipif` (`ADR-external-evidence` supersedes that
  counting clause for sources); no viewer test uses them at the Planning head.
- Bad: the declared tag list repeats rule IDs that the tests also carry.

- Good: a renamed rule with a stale tag fails the nightly and release CI instead of only a local evidence call.
- Good: with no tag at all the source writes an empty index and the step passes.
- Bad: the `viewer` job takes the full workspace sync and one pytest collection.
- Bad: any other warning of the report (an index problem, for example) also fails the step under `--strict`.
- Follow-up: if the `viewer` job time matters, weigh option B.

## 6. Confirmation

Check the Vitest reporter tests, `scripts/viewer.sh contract-index` and the strict evidence step in
`.github/workflows/ci.yml` against the viewer rules in §4.
