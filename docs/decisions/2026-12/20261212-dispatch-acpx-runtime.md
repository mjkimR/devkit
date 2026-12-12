---
id: ADR-dispatch-acpx-runtime
title: Use the acpx runtime for attributable dispatch attempts
summary: "For multi-agent dispatch, we run one installed acpx runtime per attempt to bind each turn to its exact session and launcher, accepting a small Node bridge and a versioned runtime dependency."
proposal: SPEC-dispatch-alpha
status: accepted
created_at: 2026-12-12
---

# [ADR-dispatch-acpx-runtime] Use the acpx runtime for attributable dispatch attempts

## 1. Context & Problem Statement

A caller needs to continue one reviewer without sending its next input to a replacement session.
The acpx 0.24.0 CLI guards the local record but can create a fresh upstream session on reconnect.
A temporary turn lacks continuation. `MAT-dispatch-runtime-contract` identifies the public runtime controls.

## 2. Decision Drivers

- Bind a submission to the selected local launcher and exact session.
- Keep one transport for text, images, partial answers and cancellation.
- Keep the extension optional and preserve the Codex workflow.

## 3. Considered Options

- Wrap acpx CLI commands. This saves a Node bridge but leaves the reconnect gap and separate execution paths.
- Use the installed acpx runtime through a packaged bridge (selected). This adds a versioned dependency at
  invocation and exposes exact continuation and correlated updates to one collector.

## 4. Decision Outcome

- Each assignment runs through one short-lived acpx runtime with a trusted installed launcher.
  → CAP-DLV-agent-dispatch (planned) the **Installed launchers** draft (MUST).
- A continuation targets the recorded ACP session and fails if it cannot attach.
  → CAP-DLV-agent-dispatch (planned) the **Exact continuation** draft (MUST).
- The independent command leaves the legacy workflow under `CAP-DLV-codex-dispatch`.

## 5. Consequences

The operator supplies Node, acpx and the chosen adapters. Validate the runtime contract when changing its
supported version. A peer without resume support remains useful for independent turns.

## 6. Confirmation

Exercise the installed wheel with isolated peers. Require one submission per assignment and zero submissions
when the peer rejects a requested resume. Check the legacy group without any acpx installation.
