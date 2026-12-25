---
id: CAP-DLV-agent-dispatch
title: "Foreground agent dispatch"
summary: "Run independent ACP assignments, compare original answers, inspect partial results and resume a known local session through a trusted installed launcher."
area: delivery
status: active
entrypoints:
  - extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/cli.py
  - extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/usecases.py
created_at: 2026-12-12
---

# [CAP-DLV-agent-dispatch] Foreground agent dispatch

## 1. Summary

`devkit dispatch` runs a batch of independent assignments. Each assignment selects an agent and
an optional model. A run groups the ordered results. An attempt identifies one execution. A local
session binds attempts across continuations. Each artifact belongs to just one attempt.

## 2. Scope & Boundary

- **In scope** Local selection, explicit prompt and image capture, foreground execution, ordered
  original results, private evidence, inspection, stop requests and exact session continuation.
- **Out of scope** Agent authentication, provider billing, serving model identity, network use,
  tool execution and backend session retention. The operator trusts each installed program with
  the local account. `CAP-DLV-codex-dispatch` owns the separate Codex command and skill.

## 3. Business Rules & Policies

1. **Installed launchers**: Dispatch MUST use a separate installed acpx runtime with user-selected installed
   launcher argv for each active attempt
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_config.py`).
2. **No implicit execution**: Dispatch MUST reject unknown selectors, command overrides from job data and
   missing prerequisites without shell evaluation, project launcher discovery or package installation
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_config.py`).
3. **Explicit inputs**: Dispatch MUST send only the supplied prompt and local image attachments as turn input
   without URL fetching, history replay by the caller or automatic resubmission
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_config.py`).
4. **Peer permissions**: Dispatch MUST deny ACP permission requests and disable filesystem and terminal callbacks
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_bridge.py`).
5. **Compare input**: WHEN comparing assignments, Dispatch MUST reuse the same captured text and ordered image
   bytes for every selected reviewer
   (`extensions/devkit-dispatch/tests/e2e/features/dispatch/test_dispatch.py`).
6. **Independent work**: Dispatch MUST admit independent assignments concurrently up to the requested jobs limit
   (`extensions/devkit-dispatch/tests/e2e/features/dispatch/test_dispatch.py`).
7. **Attribution**: Dispatch MUST return one result per assignment in input order with its own attempt and
   session identity, original answer, artifact evidence and outcome, including failed peers
   (`extensions/devkit-dispatch/tests/e2e/features/dispatch/test_dispatch.py`).
8. **Turn evidence**: Dispatch MUST count only matching assistant message chunks between the active session's
   prompt request and its corresponding response as answer text
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_bridge.py`).
9. **Completion**: Dispatch MUST require successful transport, a completed `end_turn`, nonblank answer or
   verified artifact, and every requested artifact for a successful result
   (`extensions/devkit-dispatch/tests/unit/features/dispatch/test_usecases.py`).
10. **Partial results**: IF an attempt fails or is interrupted, THEN Dispatch MUST retain observed partial
    output separately from successful responses
   (`extensions/devkit-dispatch/tests/e2e/features/dispatch/test_dispatch.py`).
11. **Local inspection**: WHEN asked for status, Dispatch MUST show saved evidence and current local ownership
    without starting an agent
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_state.py`).
12. **Stop ownership**: WHEN an operator requests a stop, Dispatch MUST address only the active attempt's owner
    through an attempt-specific request
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_state.py`).
13. **Bounded wait**: Dispatch MUST bound each attempt from setup through shutdown by its wall timeout plus
    at most five seconds of cancellation and local cleanup
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_process.py`).
14. **Cancellation evidence**: Dispatch MUST mark upstream cancellation unknown without explicit confirmation
    from the matching peer
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_process.py`).
15. **Single writer**: WHILE a session has an active writer or uncertain outstanding submission, Dispatch MUST
    refuse another submission to it
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_state.py`).
16. **Exact continuation**: WHEN resuming, Dispatch MUST attach to the recorded ACP session with the same
    launcher, model and working directory or fail before sending the next prompt
   (`extensions/devkit-dispatch/tests/e2e/features/dispatch/test_dispatch.py`).
17. **Fresh evidence**: Dispatch MUST reject stale or mismatched updates and previously used output locations
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_artifacts.py`).
18. **Local artifacts**: Dispatch MUST copy only validated bounded inline bytes or fresh regular files directly
    inside that attempt's private output directory into its private evidence store
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_artifacts.py`).
19. **Artifact failures**: IF an expected artifact is missing or a reported artifact is unusable, THEN Dispatch
    MUST identify the failure in the attempt result even after successful tool completion
   (`extensions/devkit-dispatch/tests/e2e/features/dispatch/test_dispatch.py`).
20. **Private records**: Dispatch MUST restrict its local records to the user and exclude raw wire events,
    credentials, thoughts and child diagnostics from reports and logs
   (`extensions/devkit-dispatch/tests/e2e/features/dispatch/test_dispatch.py`).
21. **Compare presets**: WHEN a compare preset is selected, Dispatch MUST expand its ordered selectors with
    their per-profile models before admitting work
   (`extensions/devkit-dispatch/tests/integration/features/dispatch/test_config.py`).
22. **Child executables**: Dispatch MUST bind the resolved absolute Pi and Codex executables through
    `PI_ACP_PI_COMMAND` and `CODEX_PATH` respectively, including on resume
   (`extensions/devkit-dispatch/tests/e2e/features/dispatch/test_dispatch.py`).

## 4. Interfaces & Data Contracts

The optional wheel exposes `dispatch run`, `dispatch parallel`, `dispatch compare`, `dispatch resume`,
`dispatch status` and `dispatch stop`. The [dispatch reference](../../../reference/development/reference/dispatch.md)
defines the flags, user TOML, job JSON, evidence fields and advisory codes.
`DESIGN-dispatch-state` describes private record layout. `ADR-dispatch-acpx-runtime` explains
the transport choice.

The command accepts 1–32 assignments with 1–8 concurrent workers (default 3).
The per-attempt timeout is 1–3600 seconds (default 300). Inputs and image artifacts are PNGs.
Each artifact or PNG input is at most 8 MiB. The separate input and per-attempt collection budgets
are 32 MiB. File artifacts must be nonempty.

If a job contains an unknown field or a request selects conflicting models, Dispatch MUST refuse the
entire command before launching any peer with `DISPATCH_INPUT` and exit 2
(`extensions/devkit-dispatch/tests/unit/features/dispatch/test_cli.py` and
`extensions/devkit-dispatch/tests/e2e/features/dispatch/test_dispatch.py`).

Exit 0 indicates successful collection or a completed inspection or stop operation. Exit 1 preserves
the ordered attempt results alongside failures. Exit 2 indicates refusal. A previously failed
attempt does not change the exit status of a successful inspection.
