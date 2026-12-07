---
id: ADR-vitest-rule-tags
title: Vitest rule IDs as strict literal tags
summary: For naming rules in Vitest tests, we use native literal tags declared under strictTags and read by a custom reporter in a runtime collect, to make an undeclared ID fail every vitest run, accepting a declared tag list beside the tests.
proposal: SPEC-frontend-contract-evidence
status: accepted
created_at: 2026-12-04
---

# [ADR-vitest-rule-tags] Vitest rule IDs as strict literal tags

Superseded in part by `ADR-opt-in-vitest-contract-tags`: decision 1, so a viewer test may name the rules it verifies as literal rule-ID tags and no test has to.

## 1. Context & Problem Statement

The viewer's Vitest suite is the first external evidence source (`ADR-external-evidence-sources`). Its writer must
learn, per collected test, the rule IDs it verifies and whether it is skipped, todo or expected to fail. In Vitest
5.0.5 (`docs/materials/2026-12/20261204-frontend-contract-evidence/vitest-evidence.md`): native `tags` exist per test and per `describe`, are inherited, are read by
the static parser only as literals, and must be declared in `test.tags` while `strictTags` is on (the default);
`meta` is runtime-only; `vitest list --json` emits neither tags nor modes and drops skipped tests; a reporter of a
runtime collection sees `tags`, `options.mode` and `options.fails` without running test bodies. The user decided on
native literal `tags` under `strictTags`, collected by a custom reporter in a runtime collect.

## 2. Decision Drivers

- A mistyped rule ID fails early, in the suite's own runs, as a `contract` marker fails pytest collection.
- The writer reads Vitest's own collected tree, never test source text.
- No test body runs and no result is read (`ADR-collected-rule-evidence`).
- Least extra code in tests.

## 3. Considered Options

| Option | Early failure | Cost |
| --- | --- | --- |
| A. Literal `tags` declared in `test.tags` under `strictTags`, read by a reporter over a runtime collect (selected) | An undeclared tag fails its file in every `vitest run` | A declared rule-ID list in the Vitest configuration |
| B. A helper wrapping `it`/`describe` that records IDs | Only when the helper validates | Every test changes form; parametrized tables need care |
| C. `meta` with an augmented `TaskMeta` | None until devkit validates | Runtime only, type augmentation |
| D. Rule IDs in test titles | None | Titles change; parsing text |

## 4. Decision Outcome

Chosen option: A, because strict tags fail a mistyped ID in every suite run (early-failure driver) and the reporter
reads the collected tree (no-source-text driver) without running bodies.

1. A viewer test names the rules it verifies as literal rule-ID tags on the test or an enclosing `describe`; a tag
   that contains `#` is a rule ID, other tags are ignored by the writer.
   → CAP-VIEW-repository-viewer (planned) rule "Frontend contract tags" (MUST).
2. The viewer's Vitest configuration declares every rule-ID tag in `test.tags` and keeps `strictTags` on.
   → CAP-VIEW-repository-viewer (planned) rule "Frontend contract tags" (MUST).
3. The viewer's writer is a custom Vitest reporter run over a runtime collection that runs no test body; it writes
   the contract index format with node `<file relative to DEVKIT_WORKSPACE_ROOT>::<full test name>`, `reason` `skip`
   for `skip` and `todo`, `xfail` for `fails`, and `conditional` `false`; a collected test in `only` mode makes it
   exit non-zero, because a focused test skips its siblings and `allowOnly` differs between local runs and CI. → CAP-VIEW-repository-viewer (planned) rule "Frontend
   evidence source" (MUST).
4. The repository declares the viewer source in `[tool.docs.evidence]` with `scripts/viewer.sh` as its command and
   `just viewer install` as its `setup` hint.
5. Development confirms with a probe that a rule-ID tag passes Vitest's tag-name check and that the chosen runtime
   collect invocation gives the reporter the collected tree; if no `vitest` CLI invocation does, the reporter runs
   through Vitest's Node API with the same contract.

## 5. Consequences

- Good: an undeclared or mistyped rule-ID tag fails `just viewer test` and the CI viewer job.
- Good: `describe`-level tags cover a block of tests once.
- Bad: a declared tag that does not resolve (a renamed rule) passes `vitest run` and fails only `devkit docs
  evidence`, through the source validation.
- Bad: `skipIf` and `runIf` are evaluated at collection into `skip`, so a tagged test using them is counted or
  excluded by the host's condition, unlike a pytest `skipif` (`ADR-external-evidence-sources` supersedes that
  counting clause for sources); no viewer test uses them at the Planning head.
- Bad: the declared tag list repeats rule IDs that the tests also carry.

## 6. Confirmation

The restating rules named in Decision Outcome; a viewer test of the reporter's output and `devkit docs evidence
CAP-VIEW-repository-viewer` after the tests are tagged.
