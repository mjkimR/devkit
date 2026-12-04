---
id: PROP-frontend-contract-evidence-target
title: Frontend contract evidence target blueprint
summary: "Plans the Living Spec changes that let devkit docs evidence merge project-declared evidence sources, with the viewer's Vitest suite as the first source naming rules through strict literal tags."
status: draft
proposal: SPEC-frontend-contract-evidence
created_at: 2026-12-04
targets:
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
---

# [PROP-frontend-contract-evidence-target] Frontend contract evidence target blueprint

This is the future contract for `SPEC-frontend-contract-evidence`. The planned rules are written:
`CAP-DOCS-contract-evidence` 3.3 rule 8, 3.5 rule 9 and section 3.7 rules 1-6, and `CAP-VIEW-repository-viewer`
section 6.1 rules 1-4. The rest below is the non-rule change Development makes.

## Before and after

| Need | Before | After |
| --- | --- | --- |
| A rule verified only by Vitest tests | `unverified` (27 of 28 `CAP-VIEW-repository-viewer` rules at the Planning head) | `implemented` once a tagged frontend test counts |
| Another runner in a consumer project | No path | Declare a source in `[[tool.docs.evidence.sources]]`; its command writes the contract index |
| A frontend toolchain is missing | n/a | `EVIDENCE_SOURCE_FAILED` (exit `2`) with `[FIX] just viewer install` |
| Which runner verified a test | Implicit (pytest) | `source=<name>` on every `[EVIDENCE_TEST: ...]` line and JSON test item |

## `CAP-DOCS-contract-evidence`

- Frontmatter `summary`, section 1 and section 2 In-Scope: add evidence sources (declared commands writing the
  index format, validated and merged). Out-of-Scope: a source's writer, owned by the project
  (`CAP-VIEW-repository-viewer` section 6.1 for the viewer). Replace the Out-of-Scope sentence "the index exists only
  as the file one collection run writes" with: the indexes exist only as the files one collection writes (the
  plugin's and each source's).
- When the planned rules land: delete **Evidence report** and **Lookup without collection**, rename the replacements
  to those names (rule IDs `evidence-report` and `lookup-without-collection` stay), and move them to their original
  positions.
- Section 4.2: unchanged flags. Section 4.3 and 4.4: `[EVIDENCE_TEST: ... source=<name>]` appended after
  `conditional=`. Section 4.5: `"source"` in each `tests` item of both JSON objects; the index format paragraph says a
  source writes the same object with rule IDs as written. Add the `[[tool.docs.evidence.sources]]` example of this
  repository.
- Section 4.7: add `EVIDENCE_SOURCE_FAILED` (`ERROR`, `INPUT_ERROR`,
  `devkit_docs.features.evidence.models.errors.EvidenceSourceFailedError`): a source could not start, exited other
  than `0`, wrote no valid index, or wrote rule IDs that are invalid or unresolved (each key listed with its
  `CONTRACT_MARKER_INVALID` or `DOCS_*` code in the message); message names the source and carries the bounded output;
  `[FIX]` is the source's `setup` when declared. Extend the `DOCS_CONFIG_INVALID` row with a malformed source entry;
  `RULE_EVIDENCE_UNCOLLECTED` names `EVIDENCE_SOURCE_FAILED` as a possible cause. Section 4.6: `show` keeps exit `0`
  when degraded by it.
- Section 5: add one source test to the example.

## `CAP-DOCS-namespaces`

- Section 3.1 items 1 and 7 (unnamed items, no rule IDs): `[tool.docs]` keys become `namespaces` and `evidence`;
  `evidence` is a table whose only key is `sources`, an array of tables. Every `[tool.docs]` reader (rules runs
  included) checks only that shape and fails with `DOCS_CONFIG_INVALID` when it is broken; the content of each
  entry is checked only by `devkit docs evidence` and `devkit docs show` (`CAP-DOCS-contract-evidence` section 3.7
  rule 1), so a source typo never fails a rules run or the commit gate. Section 2 In-Scope keeps only the registry; the `devkit config template` table for `docs` gains a
  commented `[[tool.docs.evidence.sources]]` example.

## `CAP-VIEW-repository-viewer`

- Frontmatter `summary` unchanged. Section 6 introduction: the frontend suite is also an evidence source (6.1).
- After tagging, remove the `Check:` sentences that only name frontend test files whose tests now carry the rule's
  tag, so a rule's evidence has one source of truth (`devkit docs show`); keep `Check:` text that names pytest files
  or explains coverage beyond the tags.

## Code, configuration and package documents

- `.devkit/config.toml`: declare the source
  `[[tool.docs.evidence.sources]] name = "viewer"`, `command = ["bash", "scripts/viewer.sh", "contract-index"]`,
  `setup = "just viewer install"`.
- `.devkit/config.toml` `[worktree] setup`: `"just init && just viewer install"` (user decision on worker-01 q1),
  with its comment saying a new worktree also gets the viewer frontend dependencies the evidence source needs.
- `scripts/viewer.sh`: add the `contract-index` action (needs `DEVKIT_CONTRACT_INDEX`; same `node_modules` check).
- `packages/devkit-viewer/frontend/`: the reporter module, `vite.config.ts` `test.tags`, and tags on the frontend
  tests of the 27 frontend-only rules of `CAP-VIEW-repository-viewer` and the frontend clauses of
  `CAP-VIEW-repository-viewer#bytes-and-formats`.
- `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md` (consumers: evidence sources are optional) and the
  `devkit_docs.features.evidence` row of the feature table in `ARCH-05-2-components`: name evidence sources.
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md` and
  `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md`: add `EVIDENCE_SOURCE_FAILED`
  to the collection codes that make the agent name the skipped check, and phrase the coverage fix of `spec-sync`
  runner-neutrally (a test naming the rule in its suite's form: a `contract` marker or a declared source's form).
  Run `uv run devkit get-context authoring` first. The drift-reconciliation playbook lists no codes and stays
  unchanged.

## Unchanged

- The `devkit-contract` pytest plugin, the `contract` marker, the counting rules of 3.2 and the status rules of 3.4.
- `ADR-collected-rule-evidence` decisions 2, 5 and 6; handoff writes its "Superseded in part by" line for decisions
  1, 3 and 4.
