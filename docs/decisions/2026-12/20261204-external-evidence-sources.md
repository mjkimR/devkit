---
id: ADR-external-evidence-sources
title: External contract evidence sources
summary: For rule evidence from suites pytest cannot collect, we let a project configure evidence sources whose command writes the contract index format that devkit validates and merges, to keep one deterministic evidence report, accepting a project-owned writer per suite.
proposal: SPEC-frontend-contract-evidence
supersedes: [ADR-collected-rule-evidence]
status: accepted
created_at: 2026-12-04
---

# [ADR-external-evidence-sources] External contract evidence sources

Superseded in part by `ADR-scoped-evidence-sources`: decisions 1 and 2, so a source may declare the capabilities its tests name and runs only when the selection holds one of them.

Superseded in part by `ADR-warning-source-keys`: decision 3, so an invalid, unresolved or out-of-scope source key is dropped and warned as `EVIDENCE_MARKER_INVALID` instead of failing inside `EVIDENCE_SOURCE_FAILED`.

## 1. Context & Problem Statement

`devkit docs evidence` and `devkit docs show` build rule evidence only from one `pytest --collect-only` run with the
`devkit-contract` plugin (`ADR-collected-rule-evidence`). Rules verified by a suite pytest cannot collect report
`unverified` whatever their tests assert: at the Planning head 27 of the 28 rules of `CAP-VIEW-repository-viewer`,
whose checks are Vitest tests under `packages/devkit-viewer/frontend/src/` (`docs/materials/2026-12/20261204-frontend-contract-evidence/vitest-evidence.md`).
`devkit-docs` is a Python wheel that consumer projects install, so any reader of another test runner's metadata
either lives in devkit (one adapter per runner, kept in step with each runner's releases) or in the project.

The user decided that the mechanism is generic: a project configures external evidence sources, each a command
writing the same versioned index JSON, which devkit validates and merges; the viewer's Vitest suite is the first
adopter.

## 2. Decision Drivers

- One evidence report and one status computation, whatever runner verifies a rule.
- Deterministic and CLI-checkable: the same tree and configuration give the same evidence.
- Rule IDs from any source pass the same resolution as a `contract` marker
  (`CAP-DOCS-contract-evidence#validation-at-collection`).
- devkit owns no knowledge of a specific non-Python runner, so a runner upgrade never needs a devkit release.
- Agent-first output: one code per failure, a deterministic `[FIX]` (`ARCH-08-1-agent-output`).

## 3. Considered Options

| Option | Drivers | Cost |
| --- | --- | --- |
| A. Configured sources: a command per suite writes the contract index format; devkit validates, canonicalizes and merges it (selected) | All; runner-neutral | Each project writes its suite's writer (the viewer a Vitest reporter) |
| B. A built-in Vitest reader in devkit (run `vitest` and parse its output) | Couples devkit to Vitest's output, which carries no tags (`vitest list --json`) | One adapter per runner in devkit; nothing for other runners |
| C. Static scan of test sources for rule IDs | Fast, no Node | Rejected for pytest by `ADR-collected-rule-evidence` (misses forms collection sees, counts dead code); same for TypeScript |
| D. Keep pytest only | No new surface | Frontend-verified rules stay `unverified` |

## 4. Decision Outcome

Chosen option: A, because it keeps one report and one status rule (single-report driver), validates every ID
through the shared resolution (resolution driver) and leaves runner knowledge in the project (runner-neutral
driver).

Supersedes in part `ADR-collected-rule-evidence`: decisions 1, 3 and 4, so configured evidence sources also write the index format, the evidence report merges them with the pytest collection, and the counting of decision 4 applies to the pytest collection while a source's counting fields are taken as written.

1. A project declares evidence sources in `[tool.docs.evidence]` of `.devkit/config.toml`, each with a `name`, a
   `command` argument list, an optional `cwd` and an optional `setup` hint; with no source declared, evidence is the
   pytest collection alone. Every `[tool.docs]` reader checks only the shape of the `evidence` table; the entries are
   checked by `devkit docs evidence` and `devkit docs show`, so a typo in a source never breaks a rules run. → CAP-DOCS-contract-evidence (planned) rule "Evidence sources" (MUST).
2. devkit runs each source's command without a shell after the pytest collection, in declaration order, capturing
   its output, passing a fresh temporary index path outside the workspace in `DEVKIT_CONTRACT_INDEX` and the
   workspace root in `DEVKIT_WORKSPACE_ROOT`, and deletes the files before exiting.
   → CAP-DOCS-contract-evidence (planned) rule "Source run" (MUST).
3. A source writes the `--contract-index` format (`version` 1, `collected`, `rules` per rule ID with `node`,
   `counted`, `reason`, `conditional`); its rule IDs are as written, and devkit applies the marker validation and
   canonical resolution of `CAP-DOCS-contract-evidence#validation-at-collection` and
   `CAP-DOCS-contract-evidence#canonical-ids` to each, reporting a failing key inside `EVIDENCE_SOURCE_FAILED`
   (`ADR-evidence-source-failure`) as the pytest path reports an invalid marker inside `EVIDENCE_COLLECTION_FAILED`.
   → CAP-DOCS-contract-evidence (planned) rule "Source validation" (MUST).
4. A source's counting fields are taken as written: devkit evaluates no runner mode; the source maps its own skip
   and expected-failure forms to `reason` `skip` and `xfail`.
5. Every reported test carries the name of its source (`pytest` for the plugin's collection); a source's tests are
   sorted by node, since a runner's collection order may depend on the host; `collected` counts the items of every
   source. → CAP-DOCS-contract-evidence (planned) rule "Source in the report" (MUST).

## 5. Consequences

- Good: rules verified by frontend tests can report `implemented` under the trust-based status; consumers with
  other runners get the same path.
- Good: no Node dependency inside `devkit-docs`; a Vitest upgrade touches only the project's writer.
- Bad: each adopter writes and maintains a writer; a writer bug can misreport counting fields, which devkit trusts.
- Bad: the `[tool.docs]` table gains a key beside `namespaces` (the `CAP-DOCS-namespaces` registry rule on the
  `[tool.docs]` keys changes).
- Follow-up: if a second project adopts Vitest, a shared reporter package becomes worth weighing.

## 6. Confirmation

The restating rules named in Decision Outcome; integration tests of the evidence feature with a fake source command.
