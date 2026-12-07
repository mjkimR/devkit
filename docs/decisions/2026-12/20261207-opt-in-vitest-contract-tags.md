---
id: ADR-opt-in-vitest-contract-tags
title: Opt-in Vitest contract tags checked in CI
summary: For frontend contract tags, we make tagging optional and run a strict evidence report in the CI viewer job, to catch stale or unresolved tags where they exist without a coverage duty, accepting the full workspace environment in that job.
proposal: SPEC-external-evidence-source-scoping
supersedes: [ADR-vitest-rule-tags]
status: accepted
created_at: 2026-12-07
---

# [ADR-opt-in-vitest-contract-tags] Opt-in Vitest contract tags checked in CI

## 1. Context & Problem Statement

`CAP-VIEW-repository-viewer` rule "Frontend contract tags" requires every frontend test to name the rules it verifies
(`ADR-vitest-rule-tags` clause 1); the viewer's configuration declares 32 tags beside the tests. Under the opt-in
direction of `MS-living-spec-status-simplification` (the opt-in contract evidence decision of
`SPEC-opt-in-contract-evidence`), a tag is a link worth keeping, not a duty. `strictTags` already fails a mistyped,
undeclared tag in every `vitest run`, but a declared tag naming a renamed or deleted rule passes Vitest and fails only
`devkit docs evidence` (`ADR-vitest-rule-tags`, Consequences), which no CI job runs. The CI `viewer` job has Node but
runs `just init viewer`, an environment without `devkit-docs` and without the test dependencies the pytest collection
of `devkit docs evidence` imports; the `workspace` job has `devkit-docs` but no Node. CI runs nightly, on release and
on dispatch, not per pull request.

## 2. Decision Drivers

- A present tag that does not resolve fails CI; an absent tag never does (no coverage duty).
- The check uses devkit's own resolution, never a second parser of rule IDs.
- No new command surface for one repository's CI.
- The job that runs it has Node and the frontend dependencies, so the source is never unavailable there.

## 3. Considered Options

| Option | Drivers | Cost |
| --- | --- | --- |
| A. The `viewer` job syncs the full workspace (`just init`) and runs `devkit docs evidence` under `--strict` after `just viewer install` (selected) | All | The `viewer` job installs every package and collects the pytest suite |
| B. A `--source NAME` option to collect only the named sources, run in the slim `viewer` environment plus `devkit-docs` | Validation without pytest | New CLI surface and a status meaning that depends on the option |
| C. Node and `just viewer install` in the `workspace` job | All | Node on both runners of the matrix |
| D. A Node script comparing the tag list with rule slugs in the Markdown | Fast | A second rule-ID parser that misses aliases and the canonical resolution |

## 4. Decision Outcome

Chosen option: A, because a strict report fails on any unresolved or out-of-scope key and on an unavailable source
(present-tag driver), resolves through devkit (resolution driver), adds no command (surface driver) and runs where
Node already is (toolchain driver).

Supersedes in part `ADR-vitest-rule-tags`: decision 1, so a viewer test may name the rules it verifies as literal rule-ID tags and no test has to.

1. A viewer test can name rules as literal rule-ID tags on the test or an enclosing `describe`; no rule requires a
   tag, and a tag that contains `#` is a rule ID.
   → CAP-VIEW-repository-viewer (planned) rule "Opt-in frontend contract tags" (MAY, MUST).
2. The CI `viewer` job syncs the full workspace environment and, after `just viewer install`, runs
   `devkit docs evidence` over its default selection under `--strict`.
   → CAP-VIEW-repository-viewer (planned) rule "Contract tags in CI" (MUST).
3. The 32 existing tags stay; removing a tag is an ordinary change of its test.

## 5. Consequences

- Good: a renamed rule with a stale tag fails the nightly and release CI instead of only a local evidence call.
- Good: with no tag at all the source writes an empty index and the step passes.
- Bad: the `viewer` job takes the full workspace sync and one pytest collection.
- Bad: any other warning of the report (an index problem, for example) also fails the step under `--strict`.
- Follow-up: if the `viewer` job time matters, weigh option B.

## 6. Confirmation

The restating rules named in Decision Outcome; the CI `viewer` job step in `.github/workflows/ci.yml`.
