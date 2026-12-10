---
id: PLAN-worker-inspect-scope-add
spec: SPEC-worker-inspect-scope-add
---

# Technical Plan: `SPEC-worker-inspect-scope-add` Additive scope paths for devkit spec worker inspect

## 1. Architecture Overview & Impact

- Target Area: the `worker` feature of `devkit-spec` (`cli/commands.py`, `usecases/inspect.py`), the
  `spec-delegate` worker validation reference, `CAP-DLV-delivery-roles` §4.1/§4.2 and the `devkit-spec` README.
- No new feature edge, layer, package or error class. `WorkerScopeUnresolvedError` (in `devkit_spec.base.errors`,
  outside the write scope) is raised with instance-level `target_files=["--scope-add"]` and a matching fix, so the
  class keeps its existing targets.
- Design/domain/operations impact: Host validation of wave-graph ranges changes from a hand-built complete scope to
  an additive option; `OPS-spec-wave-recovery` names inspection only generically and needs no edit.
  `UC-drive-development-to-integration` describes an outside-scope finding without naming the replacement flags, so
  it stays unchanged.

## 2. Component Breakdown & Interface Contracts

- **CLI** (`inspect_cmd`): new `--scope-add <path>` (`multiple=True`), help "Literal path added to the derived scope
  (repeat); source host-added". It passes the tuple as `scope_add` to the use case, which raises the exclusivity
  `ArgumentError` (exit 2, `ARGUMENT_INVALID`) when it is combined with `--scope` or `--scope-file`. `--scope`/`--scope-file` help is unchanged.
- **Use case** (`InspectWorkerUseCase.execute`): new keyword `scope_add: Sequence[str] = ()`. Each value is validated
  by `prefix()` before any check runs; `.` and prefix failures raise `WorkerScopeUnresolvedError` targeting
  `--scope-add` (exit 2). Passing both `scope` and a non-empty `scope_add` raises `ArgumentError`, so library callers
  get the same contract. After `derive_scope` succeeds, entries `{"path": p, "source": "host-added"}` are appended in
  argument order; a derivation failure keeps `checks.scope` not-run and `scope` empty. Extension evidence is
  untouched.
- **Output**: no new fields. JSON `scope` and text `[SCOPE_ENTRY: <path> source=host-added]` carry the label;
  `summarize_inspection` passes `scope` through unchanged.
- **File form**: not added. The Host adds a handful of exact sync paths it has just verified; repeating the flag
  covers that, and a second file-reading option would duplicate `--scope-file` parsing and its exclusivity rules
  for no observed need. A later need can add it without breaking this contract.
- **Guidance**: `spec-delegate/references/worker.md` — the Validate paragraph lists `--scope-add` as the additive
  exception to "an override replaces the input", and the wave-graph bullet tells the Host to verify the outputs by
  the three provenance checks, then rerun inspect with each verified path as `--scope-add`, keeping the outputs out
  of leaf `_Boundary:` declarations. The Planning follow-up-draft bullet keeps the replacement form (it already
  names the Unit; an additive form would also fit, but the bullet is outside this change's goal).
- **Living Spec**: `CAP-DLV-delivery-roles` synopsis, §4.2 scope paragraph and the sync-output paragraph in §4.1;
  README worker-inspect paragraph. Agent output follows `ARCH-08-1-agent-output` (bracket sentinel, JSON field,
  advisory with target and fix); citations follow `RULE-cli-contract`.

## 3. Verification & Test Plan

- `packages/devkit-spec/tests/integration/features/worker/test_worker_inspect.py`: AC-01 (JSON order and source,
  text sentinel, repeat), AC-02 (partial admission), AC-03 (invalid values, `.` and exclusivity, CLI exit 2 with
  target), AC-04 (an unsupported workflow keeps not-run with an added path).
- `packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py`: the reserved-output wave
  scenario also passes with `scope_add=[receipt]`, and the guidance carries `--scope-add` (AC-05).
- Commands: `just lint-check`, `just check`, `just test-affected --base fb55e8a770e63c75e1c4170a95ecd012d9c2065d`,
  `uv run --frozen devkit sync --check`, `uv run --frozen devkit rules check`.
