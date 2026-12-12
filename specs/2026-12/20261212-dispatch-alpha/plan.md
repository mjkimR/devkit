---
id: PLAN-dispatch-alpha
spec: SPEC-dispatch-alpha
---

# Technical Plan for `SPEC-dispatch-alpha`

## 1. Constitution & Invariant Review

None. At handoff 6ee11c7 the extension still exposes only Codex. The command lookup in
`ARCH-05-3-command-plugins` permits the second plugin. Keep `CAP-DLV-codex-dispatch` separate.
Use the installed runtime in `ADR-dispatch-acpx-runtime` for strict attachment.

## 2. Architecture Overview & Impact

The orchestrator registers the dispatch feature in `.devkit/architecture.toml` during Wave 1.
Add an independent dispatch feature in the optional wheel with no package edge or migration.
Update the diagrams and inventory in `ARCH-05-1-containers` and `ARCH-05-2-components` and deployment in
`ARCH-07-deployment`. The capability CAP-DLV-agent-dispatch owns observable behavior and the local
assignment, session and attempt identities. These concern only dispatch. No shared domain object changes.
The design DESIGN-dispatch-state owns the cross-process datasheet verified by interruption and resume tests.
Keep recovery in the CLI advisories and reference because no service or incident routing changes.
Repair the decision's rule references when publishing the capability.

## 3. Component & Interface Design

```text
Click → Dispatch.execute → configuration, evidence, state and process repositories
                                                          ↓
                            private Node bridge → acpx/runtime 0.24.0 → ACP peer
```

US-1 and AC-01 use `~/.config/devkit/dispatch.toml` with `bin_dirs` (absolute strings),
`profiles.NAME` (agent and optional model), `presets.NAME.agents` (ordered selectors).
Use the explicit recipes and limits of `PROP-dispatch-alpha-target`. US-2 and AC-02/03/06 use a bounded
thread pool. Capture bytes once before fan-out. AC-07 uses the standard CLI boundary and wheel entry point.
US-3 and AC-04/05 use private POSIX locks and a single owner per attempt to avoid stale signals.

```text
dispatch run --target SELECTOR [--model ID] --prompt TEXT
dispatch compare (--target SELECTOR ... | --preset NAME) --prompt TEXT [--jobs N]
dispatch parallel --file JSON [--jobs N]
dispatch resume SESSION --prompt TEXT
dispatch status [RUN | --recent]
dispatch stop ATTEMPT
```

All commands support `--format json`. Submissions accept `--timeout`. Prompt commands accept repeated
`--image` and optional `--expect image|file`. Parallel reads an array of objects with target, prompt and optional
model, images and expect. Reuse the same validators. The reference owns syntax and the advisory table.

Shared Python interface in `models.py` (dataclass fields in order, defaults shown):

```python
class Failure(Exception): code: str  # construct with one full DISPATCH_ code
class Job: target: str; agent: str; model: str | None; prompt: str; images: tuple[str, ...]; expect: str | None
class Launch: node: str; runtime: str; argv: list[str]; env: dict[str, str]
class Request:
    operation: str
    target: tuple[str, ...] = ()
    preset: str | None = None
    model: str | None = None
    prompt: str = ""
    image: tuple[str, ...] = ()
    expect: str | None = None
    file: str | None = None
    identity: str | None = None
    recent: bool = False
    jobs: int = 3
    timeout: int = 300
class Result:
    index: int
    target: str
    model: str | None
    attempt_id: str
    session_id: str
    state: str = "running"
    code: str = "DISPATCH_RUNNING"
    text: str = ""
    partial: bool = False
    cancellation: str = "unknown"
    artifacts: list[dict[str, object]]  # default empty list
    path: str = ""
```

Job images are base64 PNGs. Use one line of UTF-8 JSON per bridge message. First stdin object has
`runtime` (absolute file), `agent`, `argv`, `cwd`, `attempt_id`, `backend` (null for new), `model`,
`prompt`, `images`, `timeout` (seconds). Bridge stdout objects use a `type` discriminator.
`ready` with `backend` waits for stdin `{"type":"go"}` so the owner can durably record possible submission.
`text` with `text` carries one chunk. `artifact` with `kind` and either `data` or `path` carries one candidate.
Use `kind=invalid` for malformed reports. `done` with `stopReason` requires matching prompt reply and
resolved transport. `error` with `code` carries only a known failure code. Stdin `{"type":"cancel"}` requests cancellation.
The process exits 0 for done. No diagnostic reaches a record.

## 4. Storage & State Management

Place opaque random IDs, atomic UTF-8 snapshots, evidence, session cwd and attempt stop markers under
`~/.local/state/devkit/dispatch`. Persist ordered run membership before launch. Hold session lock through
terminal publication. Store exact resolved executable binding, backend and active attempt. An unresolved
submission blocks resume. Order recent runs by creation time. Pin a fresh output directory for direct child
reads. Bound input and output to 8 MiB per artifact and cap aggregate work.

## 5. Error Handling & Edge Cases

Return run_id, results (Result fields), errors and notices. Preserve completed peers on exit 1.
Use exit 2 for command refusals. Stable DISPATCH_ suffixes include INPUT, SETUP, MODEL, SESSION,
BUSY, UNKNOWN, TRANSPORT, TIMEOUT, STOPPED, INTERRUPTED, EMPTY, ARTIFACT and MISSING.
Stop the child group on timeout or cancellation. Report unknown cancellation without positive evidence.

## 6. Verification & Test Plan

Use the task checks below in `TASKS-dispatch-alpha` for AC-01–07. Run the public CLI with fake launchers,
an isolated wheel with and without the pinned runtime and synthetic ACP peers, and legacy tests.
Compare with the recorded pre-edit missing command and the planning fixtures of `MAT-pi-ui-review-results`.
Rerun affected tests and E2E on the final source and verify committed rules against main.
