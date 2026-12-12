---
id: PROP-dispatch-alpha-target
title: Target Living Spec Structure for Dispatch
status: draft
proposal: PROP-dispatch-alpha
created_at: 2026-12-12
targets:
  - file: docs/capabilities/delivery/CAP-DLV-agent-dispatch.md
  - file: docs/designs/delivery/DESIGN-dispatch-state/design.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/architecture/ARCH-07-deployment.md
  - file: docs/development/reference/dispatch.md
---

# [Blueprint] PROP-dispatch-alpha: Target Living Spec Structure for Dispatch

## 1. System Capabilities Plan

### CAP-DLV-agent-dispatch (new)

One foreground command runs independent assignments. An assignment selects one agent and optional model.
An attempt is one execution of that assignment. A continuation adds an attempt to the same local session.
An artifact belongs to exactly one attempt. The existing Codex group stays under `CAP-DLV-codex-dispatch`.
Upstream agents own login, entitlement, tool execution and continuity beyond ACP.

1. **Installed launchers**: Dispatch MUST use a separate installed acpx runtime with user-selected installed
   launcher argv for each active attempt.
2. **No implicit execution**: Dispatch MUST reject unknown selectors, command overrides from job data and
   missing prerequisites without shell evaluation, project launcher discovery or package installation.
3. **Explicit inputs**: Dispatch MUST send only the supplied prompt and local image attachments as turn input
   without URL fetching, history replay by the caller or automatic resubmission.
4. **Peer permissions**: Dispatch MUST deny ACP permission requests and disable filesystem and terminal callbacks.
5. **Compare input**: WHEN comparing assignments, Dispatch MUST reuse the same captured text and ordered image
   bytes for every selected reviewer.
6. **Independent work**: Dispatch MUST admit independent assignments concurrently up to the requested jobs limit.
7. **Attribution**: Dispatch MUST return one result per assignment in input order with its own attempt and
   session identity, original answer, artifact evidence and outcome, including failed peers.
8. **Turn evidence**: Dispatch MUST count only matching assistant message chunks between the active session's
   prompt request and its corresponding response as answer text.
9. **Completion**: Dispatch MUST require successful transport, a completed `end_turn`, nonblank answer or
   verified artifact, and every requested artifact for a successful result.
10. **Partial results**: IF an attempt fails or is interrupted, THEN Dispatch MUST retain observed partial
    output separately from successful responses.
11. **Local inspection**: WHEN asked for status, Dispatch MUST show saved evidence and current local ownership
    without starting an agent.
12. **Stop ownership**: WHEN an operator requests a stop, Dispatch MUST address only the active attempt's owner
    through an attempt-specific request.
13. **Bounded wait**: Dispatch MUST bound each attempt from setup through shutdown by its wall timeout plus
    at most five seconds of cancellation and local cleanup.
14. **Cancellation evidence**: Dispatch MUST mark upstream cancellation unknown without explicit confirmation
    from the matching peer.
15. **Single writer**: WHILE a session has an active writer or uncertain outstanding submission, Dispatch MUST
    refuse another submission to it.
16. **Exact continuation**: WHEN resuming, Dispatch MUST attach to the recorded ACP session with the same
    launcher, model and working directory or fail before sending the next prompt.
17. **Fresh evidence**: Dispatch MUST reject stale or mismatched updates and previously used output locations.
18. **Local artifacts**: Dispatch MUST copy only validated bounded inline bytes or fresh regular files directly
    inside that attempt's private output directory into its private evidence store.
19. **Artifact failures**: IF an expected artifact is missing or a reported artifact is unusable, THEN Dispatch
    MUST identify the failure in the attempt result even after successful tool completion.
20. **Private records**: Dispatch MUST restrict its local records to the user and exclude raw wire events,
    credentials, thoughts and child diagnostics from reports and logs.
21. **Compare presets**: WHEN a compare preset is selected, Dispatch MUST expand its ordered selectors with
    their per-profile models before admitting work.
22. **Child executables**: Dispatch MUST bind the resolved absolute Pi and Codex executables through
    `PI_ACP_PI_COMMAND` and `CODEX_PATH` respectively, including on resume.

### Interface and verification

Use `uv run devkit dispatch` with the following operations. Keep exact syntax and a code table in the
dispatch reference. A profile in user TOML binds only an agent and optional model. A selector is an agent
name or `@profile`. Repeated selectors remain distinct by assignment index.

- `run --target pi --model ID --prompt TEXT` runs one assignment.
- `parallel --file jobs.json --jobs 3` reads an ordered array of objects with `target`, `prompt` and optional
  `model`, `images` and `expect`. Reject conflicting profile overrides and unknown fields.
- `compare --target @visual --target codex --prompt TEXT --image screen.png` accepts repeated images and
  selectors. Alternatively, use `compare --preset design-review --prompt TEXT --image screen.png`
  with `[presets.design-review]` and `agents = ["codex", "antigravity", "@visual"]` in the user TOML.
  A profile such as `[profiles.visual]` can select `agent = "pi"` and a model. Reject nested presets,
  mixing preset and direct selectors, and unknown references before launch. Test ordered expansion in B.
  Both batch modes default to three concurrent attempts. Bound jobs to 1–8 and the batch to 32.
- `status` lists active IDs and states. `status RUN --format json` returns saved partial and terminal results.
  `status --recent` includes the last 20 runs by creation time, including runs whose owner died.
- `stop ATTEMPT` records a request. Report already terminal, requested or interrupted distinctly.
  `resume SESSION --prompt TEXT` runs one new attempt and returns the parent session and its new run ID.
  Support images on run and resume. Allow `--timeout` in seconds on submissions, default 300, range 1–3600.
- Allow `--expect image|file` on run, resume and compare. Document bounded PNG input and output plus opaque
  nonempty files. Reject malformed base64, invalid PNG structure or truncated data, oversize content, links,
  path escapes, special files and remote references. Read flat filenames through a pinned directory descriptor
  with no symlink following. Check the opened file and size before and during copy. Give the adapter the fresh
  directory through `DISPATCH_OUTPUT_DIR`. Accept image blocks and documented completed tool content or
  `rawOutput` fields only. Verify stored copies with SHA-256 and size. No inference from prose paths.

Use `ARCH-08-1-agent-output`, `CAP-CLI-agent-cli-toolkit` and `CAP-ADV-agent-advisory-protocol`.
Text sentinels carry run and attempt facts and a private answer location. JSON includes `run_id`,
`results`, `errors` and `notices`. Each result identifies index, target, requested model, attempt, session,
state, code, original text, partial flag, cancellation evidence and artifacts with digest, size, path or reason.
Exit 0 for success or successful inspection, 1 for completed collection with negative outcomes, 2 for command
refusal. Keep collected results alongside errors. Use stable `DISPATCH_` codes for setup, unsupported model
or session, busy or unknown identity, transport, timeout, stop, interrupted, missing answer and artifact
failures. Keep fixes actionable without exposing command lines, environment, raw errors or auth values.

## 2. Use Cases Plan

No existing screen or workflow changes. Exercise these scenarios through the installed command.

| Case | Given / When | Required observation |
| --- | --- | --- |
| A | Pi and one profile with a requested model, project launcher traps | Verify actual Pi RPC receiver despite inherited `PI_ACP_PI_COMMAND`, `PATH` and prefixed overrides. Missing adapter gives setup guidance. |
| B | Three synchronized peers, one offline, two conflicting answers | Overlapping work within the limit, identical image digests and text, stable ordered results, exit 1. |
| C | Independent jobs, startup and replay messages, timeout after partial text | Correct per-job input, startup excluded, partial text survives status, bounded exit. |
| D | Stop during execution, crash the parent, then inspect | Only the intended attempt stops, no stale PID signal, interrupted records recover and uncertain cancellation stays visible. |
| E | Resume one known idle session, then try concurrent, mismatched and unsupported cases | Same ACP ID and fresh attempt on success, no replacement session or extra prompt on refusal. |
| F | Inline PNG, fresh file, stale or linked path, truncated, oversized and absent output | Only validated private copies match the expected bytes. Failures remain explicit even with `end_turn`. |
| G | Install the wheel in isolation with and without the runtime | Packaged bridge runs against a fake peer. Help and existing Codex tests pass without Node or acpx. |

## 3. Architecture & Decision Impact

Update the optional extension diagram and inventory in `ARCH-05-1-containers`, the diagram and feature row
in `ARCH-05-2-components`, and the two command registrations and opt-in prerequisites in `ARCH-07-deployment`.
`PADR-dispatch-acpx-runtime` records the runtime choice. Repair the promoted decision's planned traces when
writing the capability. `ARCH-05-3-command-plugins` §§1–3 already permits this registration.
Keep the existing tool closure and the skill-specific scope of `ADR-global-tool-dispatch-invocation`.

## 4. Development Conventions & Governance

Add the `dispatch` entry point in the extension and declare the feature in `.devkit/architecture.toml`
without a cross-feature edge. Keep the bridge beside its repository adapter in the wheel.
Use explicit trusted binary directories and absolute argv. Start Node with a minimal environment and
a trusted PATH. Exclude inherited launcher, loader and `ACPX_AUTH_*` overrides before Node starts.
Bind both adapter and underlying CLI paths to the session. Test refusal after either changes. Document npm prefix setup with a pinned acpx
bin symlink, supported Node version and per-agent install and login checks in the extension README.
Show installed Pi plus pi-acp, installed Codex selection with `CODEX_PATH`, `agy acp` and Claude ACP.
Separate CLI subscription access from API billing and image-tool availability. Keep setup manual.
Test a fake runtime in the standard suite and the real installed runtime with an isolated local ACP peer
when available. Report skipped live or runtime paths by agent. No new workflow, bundle or provider SDK.

## 5. System Before & After Comparison

The optional wheel exposes a Codex runner and skill. It gains an independent opt-in group with a shared
runner for single, parallel, compare and resumed turns. Status and stop use local records without Node.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Destination and owner | Source and verification |
| --- | --- | --- |
| Domain | CAP-DLV-agent-dispatch owns the observable attempt and session distinction. No shared workflow identity changes. | The existing Codex session in `CAP-DLV-codex-dispatch` stays separate. Verify cases B and E. |
| Design | Create DESIGN-dispatch-state for the private cross-process data format and ownership mechanism. | Derive a datasheet from the state repository and verify its example against cases C–E. |
| Operations | Keep setup and recovery actions with the CLI advisories and dispatch reference. No external service or shared incident routing changes. | Use the observed failure codes and local records to check recovery instructions in cases A, C and D. |

The datasheet specifies private user state outside the checkout, generated opaque IDs, run membership,
binding and attempt records, atomic UTF-8 JSON snapshots, owner locks and attempt-specific stop markers.
Use mode 0700 directories and 0600 records. Hold a session lock through final publication. On owner loss,
preserve the last complete snapshot and expose interruption. Persist the ACP handle identity before prompting.
Treat a possibly submitted turn with no terminal response as unresolved. Stop via the owning foreground
process, with cancellation followed by bounded termination of its own child group. Never signal from a saved PID.
