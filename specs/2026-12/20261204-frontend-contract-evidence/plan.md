---
id: PLAN-frontend-contract-evidence
spec: SPEC-frontend-contract-evidence
---

# Technical Plan: `SPEC-frontend-contract-evidence` Contract evidence from frontend tests

## 1. Constitution & Invariant Review

None. The change implements the accepted `ADR-external-evidence-sources`, `ADR-evidence-source-failure` and
`ADR-vitest-rule-tags`, which supersede decisions 1, 3 and 4 of `ADR-collected-rule-evidence`, and lands the planned
rules of `CAP-DOCS-contract-evidence` (3.3 rule 8, 3.5 rule 9, 3.7 rules 1-6) and `CAP-VIEW-repository-viewer` 6.1
rules 1-4. No feature edge is added: `devkit_docs.features.evidence` already depends on
`devkit_docs.features.documents` (`.devkit/architecture.toml`), which parses `[tool.docs]`
(`ARCH-05-2-components`). Use cases stay the only exposed operations (`ARCH-08-1-agent-output` output contract).

## 2. Architecture Overview & Impact

- `devkit_docs.features.documents.repositories.config`: `[tool.docs]` accepts `evidence`, a table whose only key is
  `sources`, an array of tables; only that shape is checked here (`CAP-DOCS-namespaces` 3.1). `DocsConfig` keeps the
  raw entries as `evidence_sources`; the config template gains a commented `[[tool.docs.evidence.sources]]` table.
- `devkit_docs.features.evidence`:
  - `models/source.py` (new): `EvidenceSource(name, command, cwd, setup)`.
  - `services/sources.py` (new): `parse_sources(root, entries)` checks every entry (exact keys, name grammar,
    uniqueness, never `pytest`, non-empty string `command`, canonical existing `cwd`, one-line `setup`) and raises
    `DocsConfigError` naming the value; `merge(...)` builds the merged `EvidenceIndex`; `validate_keys(...)`
    checks and canonicalizes a source's `rules` keys through `split_citation` and `DocumentIndex.lookup_rule`.
  - `repositories/sources.py` (new): `run_source(root, source)` runs the command without a shell from its `cwd`,
    capturing output, with a fresh `DEVKIT_CONTRACT_INDEX` in a `tempfile.TemporaryDirectory` and
    `DEVKIT_WORKSPACE_ROOT`; returns `SourceRun(started, returncode, output, index)`; the directory is removed on
    every path.
  - `models/evidence.py`: `EvidenceTest` gains `source` (default `pytest`); `to_dict` stays the index item and
    `report_dict` adds `"source"`.
  - `models/errors.py`: `EvidenceSourceFailedError` (`EVIDENCE_SOURCE_FAILED`, `INPUT_ERROR`), whose `fix` is the
    source's `setup` when declared.
  - `usecases/collect.py`: `CollectEvidenceUseCase.execute(root, index=None)` reads the sources first (config
    errors before any collection), runs pytest, then each source in order; the first failure stops it.
  - `usecases/show.py`: `EVIDENCE_SOURCE_FAILED` joins the degrading causes; `report.py`, `cli/commands.py`,
    `cli/show.py`: `source=` on `[EVIDENCE_TEST: ...]` and `"source"` in JSON tests.
- `packages/devkit-viewer/frontend/`: `contract-index.ts` (new entry run by Node's type stripping) collects through
  Vitest's Node API (`createVitest` + `collect(undefined, { staticParse: false })`, which imports modules and runs no
  test body) and writes the index with `src/evidence/contractIndex.ts` (new pure mapping, unit-tested);
  `vite.config.ts` declares `CONTRACT_RULES` as `test.tags` with `strictTags: true`; tests get rule-ID tags.
- `scripts/viewer.sh`: the `contract-index` action (needs `DEVKIT_CONTRACT_INDEX`, same `node_modules` check).
- `.devkit/config.toml`: the source `viewer` and `[worktree] setup = "just init && just viewer install"`.
- Bundle text: `reconcile-reviewer.md` and `spec-sync/SKILL.md` name `EVIDENCE_SOURCE_FAILED`; `devkit sync`
  refreshes `.devkit/installation.json`.

Probe results (this worktree, Vitest 5.0.5): a tag `CAP-VIEW-repository-viewer#derivation` passes the tag-name
check and an undeclared one fails its file under `strictTags`; `vitest list --no-static-parse` prints the list but
calls no reporter hook, and the Node API collect fires no `onTestModuleCollected`, while its returned `TestModule`s
carry `tags` (inherited), `options.mode` (`run`/`skip`/`todo`) and `options.fails`. `it.only` becomes mode `run` with
siblings `skip`; the module task carries `containsOnly`. The writer therefore uses the Node API fallback of
`ADR-vitest-rule-tags` decision 5 instead of a reporter.

## 3. Component & Interface Design

```text
devkit docs evidence|show
  -> read_docs_config (shape) -> parse_sources (entries; DOCS_CONFIG_INVALID)
  -> pytest --collect-only --contract-index      (EVIDENCE_COLLECTION_* / PLUGIN_DISABLED)
  -> for source in declaration order: run_source -> parse index -> validate_keys   (EVIDENCE_SOURCE_FAILED)
  -> merge: pytest tests (collection order), then each source's (sorted by node); collected = sum
```

```toml
[[tool.docs.evidence.sources]]
name = "viewer"
command = ["bash", "scripts/viewer.sh", "contract-index"]
setup = "just viewer install"
```

Viewer node ID: `<test file relative to DEVKIT_WORKSPACE_ROOT>::<TestCase.fullName>` (Vitest joins describe and
test names with ` > `).

## 4. Error Handling & Edge Cases

- `EVIDENCE_SOURCE_FAILED` message forms: `source <name>: could not start <command>: <OS error>`, `exited <n>`,
  `wrote no contract index`, `the contract index is malformed: <reason>`, or `invalid rule IDs:` with one line per key
  `<CODE> <key> node=<first node>: <message>`; the output tail (last 40 lines) follows for the run failures.
- A test listed under two keys resolving to one rule counts once (dedupe by `(source, node)` within a rule).
- The viewer writer exits `2` for a missing `DEVKIT_CONTRACT_INDEX`/`DEVKIT_WORKSPACE_ROOT`, `1` for a collection
  error (failed module or unhandled error) or a focused test, writing no index in every failure.

## 5. Design, Domain and Operations Impact

Unaffected. `devkit docs refs CAP-DOCS-contract-evidence --direction in` lists no design or domain document for the
evidence feature; the operations-facing fact (Node needed for evidence in this repository) is the `setup` hint and
`CAP-VIEW-repository-viewer` section 6.1.

## 6. Verification & Test Plan

- Unit: `packages/devkit-docs/tests/unit/features/evidence/test_sources.py` (entry parsing, key validation, merge
  order); `packages/devkit-docs/tests/unit/features/documents/` config shape tests.
- Integration: `packages/devkit-docs/tests/integration/features/evidence/test_sources.py` with Python-script sources
  (missing executable, non-zero exit, no index, malformed index, invalid and alias keys, env and cleanup, `show`
  degradation, malformed entry before collection).
- E2E: `packages/devkit-docs/tests/e2e/features/evidence/test_evidence.py` gains one source in the CLI output.
- Frontend: `src/evidence/contractIndex.test.ts` (mapping, inherited tags, modes, focus) and
  `src/evidence/contractTags.test.ts` (declared tags, strictTags); `bash scripts/viewer.sh test|lint|check`.
- Outcome: `uv run devkit docs evidence CAP-VIEW-repository-viewer --limit 0` before (source undeclared:
  `implemented=1 unverified=27 planned=4`) and after.
- Repository: `just lint`, type checks, `just test-affected`, `uv run devkit rules check`.
