---
id: MAT-dispatch-runtime-contract
title: Dispatch transport and recovery evidence
summary: "The acpx 0.24.0 package exposes strict session attachment, image inputs and raw prompt updates. These checks identify the local test boundary and leave live provider behavior unverified."
created_at: 2026-12-12
---

# [MAT-dispatch-runtime-contract] Dispatch transport and recovery evidence

At `e85a551112f6d78077e6897332ead2a1c6f5e817`, `CAP-DLV-codex-dispatch` §§1–2 and
`extensions/devkit-dispatch/pyproject.toml:15–21` assign the existing group and bundle to Codex.
The package declaration in `.devkit/architecture.toml:165–172` admits only that feature.
`ARCH-05-3-command-plugins` §§1–3 admits a second group without changing command lookup.
`ADR-global-tool-dispatch-invocation` §4 limits the skill exception to the existing invocation.

### Planning comparison

| Option | Evidence | Cost and limit |
| --- | --- | --- |
| Minimal CLI wrapper | `MAT-oss-dispatch-results` lines 85–119, `MAT-pi-ui-review-results` lines 48–108 | Structured stdin works for a single temporary turn. Separate session management and a fallback guard are still needed. |
| One bridge to the runtime | Package locations below | One packaged Node file and a version check. Exact resume and cancellation use upstream APIs across all operations. |

Inspect the public [acpx 0.24.0 tarball](https://registry.npmjs.org/acpx/-/acpx-0.24.0.tgz) without
running it. Paths below are under `package/dist/`. The [CLI reference](https://github.com/openclaw/acpx/blob/1e3a7298508e0e858d510fab873ecdfb5ad2d97e/docs/CLI.md)
covers the CLI alternative.

- `cli.js:555–607,1292,1558–1615` parses `--file -`, checks `prompt -s NAME --expect-record ID`
  against a local record and loads project settings. `compare` rejects `--agent`.
  `input-file-VVeYYpOe.js:124,252–267` allows an explicit raw launcher without a positional agent.
  `agent-registry-CxHnncpc.js:373–455` includes package-exec commands and a separate Antigravity server.
  `queue-owner-runtime-CLNlebA9.js:10440–10454,10736–10802` permits fresh fallback on some reconnects.
- `../package.json` exports `./runtime` and `./package.json`, declares `bin.acpx = dist/cli.js`
  and requires Node 22.13.0 or later. Resolve the configured npm bin symlink, check its package name,
  version and bin target, then import the package's declared runtime file by absolute file URL.
  A missing or incompatible installation produces a setup error. Never import from project resolution.
- `runtime.d.ts:55–122,430–508,849–907` and `agent-registry.d.ts:59–64` support
  `createAcpRuntime` with a one-entry argv resolver, in-memory load/save store, no MCP servers,
  `permissionMode: "deny-all"`, `fs: false` and `terminal: false`.
  `ensureSession({sessionKey, agent, mode: "persistent", cwd, resumeSessionId})` accepts the prior
  `backendSessionId` on continuation. A fresh in-memory store per process forces a real upstream
  load or resume. See `runtime.js:913–932,1345–1353,1990–1996,2784–2809`. No provider history import.
  If given a model, use `setModel({handle, model})` before submitting. Report only requested identity.
- `startTurn({handle, mode: "prompt", requestId, text, attachments, timeoutMs})` accepts required
  `{mediaType, data}` blocks with base64 data. Drain events and check `turn.result` separately.
  `runtime.d.ts:333–357,482–487` distinguishes transport acceptance, turn result and wire observation.
  `runtime.js:955–968,1079` connects `onAcpMessage(direction, message)` to the owned session.
  `queue-owner-runtime-CLNlebA9.js:4685–4726,6090–6099` forwards session updates before parsing,
  including tool content and raw output, with replay suppression. Outbound observation precedes writing.
  Use one prompt window and one source for chunks. Never echo the raw stream.
- `turn.cancel()` requests cancellation. `runtime.js:1945–1950` may defer that request.
  `MAT-pi-ui-review-results` lines 97–108 and 196–219 show the timeout and missing-byte cases.
  The bridge still needs an independent wall deadline and artifact validation.

`MAT-pi-ui-review-results` lines 157–164 identify the secondary Pi executable.
`queue-owner-runtime-CLNlebA9.js:4184–4191,4226–4256` inherits the parent environment by default and
protects keys promoted from `ACPX_AUTH_*` against overrides. Control the environment before spawning Node.

The source inspection establishes API availability only. Exercise the packaged bridge against an isolated
ACP fixture with the pinned runtime during Development. Synthetic adapters cannot prove login, entitlement,
provider receipt, tool behavior, live cancellation or durable session support for any of the four peers.
