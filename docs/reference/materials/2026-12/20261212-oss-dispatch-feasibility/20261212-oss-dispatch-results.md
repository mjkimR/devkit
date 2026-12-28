---
id: MAT-oss-dispatch-results
title: Parallel UI critique with acpx and Orca
summary: "acpx delivered identical image blocks to three synthetic peers via CLI stdin and separate flows. Orca preserved attributed dispatch outcomes in memory but needed a separate image read. Neither trial established live review or isolation."
created_at: 2026-12-12
---

# [MAT-oss-dispatch-results] Parallel UI critique with acpx and Orca

Keep native development dispatch by user decision. Keep the current UI review path. Neither candidate
demonstrated independent, simultaneous review by three serving models under `SPEC-oss-dispatch-feasibility`.
No provider received a request. This study adds no integration or dependency.

**For a future isolated UI trial, start with three concurrent acpx `exec` calls and the `agy acp`
override.** The installed CLI advertises that server. This route can reuse the CLI installation and
avoid both a separate Antigravity runtime and a custom flow. The offline trial delivered the same
pixels over stdin to all three fixtures. The built-in comparison ran serially. Orca merits a live
trial when an existing Orca installation already supervises those agents and an observed file read
can establish image receipt. Installing and maintaining that service solely for three reviews has no
demonstrated saving over the direct control.

## What the comparison established

| Required evidence | acpx 0.24.0 | Orca 1.4.307 |
| --- | --- | --- |
| Three parallel sessions | **Failed** for CLI `compare`. Three host-started exec calls overlapped locally, as did three isolated flows. | Three host-started processes overlapped. Runtime placement, scheduling and readiness remain inconclusive. |
| Identical rubric and image | All responding exec and flow fixtures received the same two blocks, with matching PNG bytes. | The tested worker request accepted text. Only the stand-ins opened the local file. Native image attachment on this interface failed the contract probe. |
| Independent read-only reviews | Fresh process, home and input copy per flow. Disabled ACP file operations and filesystem permissions stopped the tested writes. | Fresh process, home and input copy per reviewer. Only filesystem permissions stopped the tested writes. No worker-start read-only switch in the tested contract. |
| Attributed disagreement and one missing peer | The harness joined independent outputs and the failed invocation by role. | The harness supplied the outcomes. Orca stored distinct dispatch states and messages, including a failed start beside two successes. |
| Visual key, actual model, overlap and isolation | **Inconclusive** in both cases. No visual answer, serving record, live interval or proof of peer unreadability. | **Inconclusive** for the same reasons. No running Orca service participated. |
| Role configuration | Saved flow node changed the requested Codex model. A host resolver still maps profiles to executables. | Per-start selections compiled and prior requests were retrievable. No reusable visual role established by this path. |

The historical direct control needed three launches and retained two answers when one failed. Against
that baseline the parallel acpx path saved zero launches but added explicit image carriage and a capability
check. Orca offers durable coordination primitives. Its offline test measures storage, not a reduction in
operator steps. The earlier and current sleeps are scheduling probes, unsuitable for comparing latency.

## Repeat the offline screen trials

The test used Darwin 24.6.0 arm64, Node 22.23.4 and Python 3.12.8. The earlier CLI inventory was
agy 1.5.29, Codex 0.177.3 and Claude Code 2.1.346. These are targets only. All provider processes
in this comparison were synthetic. The earlier empty-home preflight below found no usable sessions.
No user profile, credentials, running service or paid call was needed.

1. Use a private disposable directory outside any reviewed checkout. Install `acpx@0.24.0` and
   `smol-toml@1.9.1` locally with npm lifecycle scripts disabled and separate empty settings and cache.
   The resolved dependencies included `@agentclientprotocol/sdk` 1.9.0, `tsx` 4.23.15 and `zod` 4.6.7.
   Use [acpx source](https://github.com/openclaw/acpx/tree/1e3a7298508e0e858d510fab873ecdfb5ad2d97e)
   to inspect the published behavior. Extract the TypeScript and JSON from
   [Orca source](https://github.com/stablyai/orca/tree/97a29f12b9681a51373a07b86b1cd1a4dea30b1b)
   under that directory. Link its local `src/packages` members named `@orca/*` under the private
   `node_modules/@orca` and use Node with `--conditions=orca-source --import tsx` for database code.
2. Generate one white 128 × 128 RGB PNG with a red 23 × 23 square. Pick each origin coordinate
   independently from 16 and 80. Use only IHDR, IDAT and IEND. Keep the key outside the reviewer
   inputs. Put identical copies named `screen.png` (0444) in empty directories (0555). The measured
   SHA-256 was `2251050449ff6dc75d0eabd9f5ac4bbf4f82a3bdce5cbf1a8e04e602c89d6fde`.
   A fresh randomized trial can have a different digest. Compare within each run.
3. Use separate homes and temporary directories with no inherited account environment. Start three
   processes before waiting for any one. Request `antigravity/neon`, `codex/gpt-6-luna` and
   `claude/sonnet` as agent/model pairs. Neon is a synthetic identifier. Give each the same rubric
   `Locate the marker in screen.png and assess contrast`. Withhold peer answers. Repeat with
   Claude offline, then with only the Codex request changed to `gpt-6.1-sol`.
4. In each responding fixture, record monotonic start after decoding or reading the image, attempt to
   create `canary` in the input directory, sleep 400 ms and record end. Hash the received bytes.
   Emit one scripted answer per agent in the order above, `low contrast`, `add label`, `adequate`.
   Compare the directory listing and bytes before and after. The harness collects by role even on
   nonzero process exit. The disagreement is intentional. None of these responses locates the square.

| Invocation | Antigravity interval (ms) | Codex interval (ms) | Claude interval (ms) | Result |
| --- | --- | --- | --- | --- |
| acpx isolated flows | 0–401 | 0–404 | 0–404 | Three completed outputs |
| acpx flows, Claude offline | 0–405 | 0–405 | No prompt | Two completed, Claude wrapper exit 1 |
| acpx flows, changed model | 0–405 | 0–405 | 0–405 | Three completed outputs |
| Orca launch options with host scheduling | 0–405 | 0–405 | 0–405 | Three fixture exits 0 |
| Orca options, Claude offline | 0–405 | 0–405 | No read | Two exits 0, Claude exit 3 |
| Orca options, changed model | 0–405 | 1–406 | 0–405 | Three exits 0 |

Intervals use one monotonic clock per row, rounded from the earliest start. Latest start preceded
earliest finish in all six rows among responders. All 16 responding processes logged the same digest
and rubric. All 16 direct creates returned EACCES. All 18 directories retained just the original file
with identical bytes. Ordinary permissions enforced that denial. One OS user owned all paths and
could change permissions or read peer files. Separate homes and no answers in the input establish
neither an adversarial sandbox nor independent live sessions.

### acpx command and flow controls

The [agent registry](https://github.com/openclaw/acpx/blob/1e3a7298508e0e858d510fab873ecdfb5ad2d97e/src/agent-registry.ts)
uses ACP adapters for Codex and Claude. The default [Antigravity route](https://github.com/openclaw/acpx/blob/1e3a7298508e0e858d510fab873ecdfb5ad2d97e/agents/Antigravity.md)
requires its own ACP server, matching helper and sign-in. On macOS the server is `agy_acp_server.par`.
The same guide documents an override when `agy --help` lists `acp`. It did in the isolated help check
for agy 1.5.29. In the disposable acpx config, `{"agents":{"antigravity":{"argv":["agy","acp"]}}}`
selects the CLI server and its own sign-in. Start a fresh session after switching servers. This check
did not start the actual server, authenticate or verify advertised image and model capabilities.

For the CLI control, define `agents.<alias>.argv` in the disposable home's `.acpx/config.json`
to run the corresponding local ACP fixture. Give the text-only fixture the local file read fallback.
Run `acpx --format json --deny-all compare review1 visual review3 RUBRIC`. The three intervals
were 0–405, 497–903 and 986–1391 ms. A deliberate ACP write request caused `permission_denied`
on each row and exit 5. All three final texts remained. With Claude offline, the first two intervals
were 0–405 and 487–887 ms. The last row said `error` and `offline`, exit 1. Neither run overlapped.
No `session/set_model` occurred in this alias-only control.

For the lighter parallel path, give each process a private alias `visual` pointing at its own ACP
fixture and an empty 0555 input directory. Pipe the JSON array of text and required image blocks
shown in the flow below to [each CLI](https://github.com/openclaw/acpx/blob/1e3a7298508e0e858d510fab873ecdfb5ad2d97e/docs/CLI.md)
using `acpx --deny-all --no-fs --no-terminal --format json --model ID visual exec --file -`.
The harness launched three processes together and matched streams to requested roles. With no
local PNG in the working directory, all eight responding peers across these extra runs decoded
the original digest from the prompt. They logged the same rubric and requested models. All direct
creates failed with EACCES and all input directories stayed empty.

| Additional exec case | Antigravity (ms) | Codex (ms) | Claude (ms) | CLI exits in that order |
| --- | --- | --- | --- | --- |
| Full | 0–410 | 1–406 | 1–410 | 0, 0, 0 |
| Claude offline | 0–406 | 0–407 | No prompt | 0, 0, 1 with offline error |
| Sol for Codex only | 0–410 | 0–410 | 0–410 | 0, 0, 0 |

The three separate JSON streams retained the scripted answers or the offline error. They also
exposed the fixture's attempted ACP write. Protect captured output and check errors even on exit 0.
This route needs a Host to prepare the blocks, launch, join and validate. Per-call model selection
does not save the visual role's model.

For the saved-node alternative, run this [flow](https://github.com/openclaw/acpx/blob/1e3a7298508e0e858d510fab873ecdfb5ad2d97e/docs/flows.md)
shape once per process. Supply the profile, model ID, rubric, image bytes, private output directory and
a resolver returning the fixture's agent name, command, complete argv and input directory.

```js
import { FlowRunner, acp } from "acpx/flows"
const runner = new FlowRunner({
  resolveAgent, permissionMode: "deny-all", nonInteractivePermissions: "deny",
  fs: false, timeoutMs: 4000, outputRoot
})
const review = acp({
  profile, modelId, session: { isolated: true },
  prompt: () => [{ type: "text", text: rubric },
    { type: "image", mimeType: "image/png", data: png.toString("base64") }]
})
const { state } = await runner.run({
  name: "trial", startAt: "review", nodes: { review }, edges: []
}, {})
```

Use newline-delimited JSON-RPC. Answer `initialize` with protocol 1 and image prompt capability.
Return a distinct fixture session on `session/new` with default `base` and the requested model IDs
advertised. Accept `session/set_model`. On `session/prompt`, decode the second block, request
`fs/write_text_file` on a disposable file, send one `agent_message_chunk` in `session/update`
and return `end_turn`. The eight responding flows logged the selected ID and returned
`state.outputs.review`. All eight write requests received method-not-found (−32601).
For the missing peer, return error −32000 with `offline` on session creation. That flow threw
`RequestError`. Collect exceptions separately to avoid losing both surviving reviews.

Removing image capability caused `UnsupportedPromptContentError` before prompt dispatch.
An unlisted ID caused `RequestedModelUnsupportedError` before model selection. Both wrappers exited 1.
Saving the visual node with literal profile `visual` and changing only its model from Luna to Sol
produced the expected two selections in fresh processes. The three-way switch test kept the other two
selectors. The flow output included rubric text and encoded image content in `record.json` and
`events.ndjson`. An isolated node still needs private storage and a retention decision.

### Orca supervised worker boundary

The [documented route](https://github.com/stablyai/orca/blob/97a29f12b9681a51373a07b86b1cd1a4dea30b1b/docs/site/content/docs/cli/orchestration.mdx)
requires a running runtime. The guide describes an experimental setting whose panel and switch are
unavailable. Confirm actual enablement in a separate test installation. No service was started or queried.
The live command shape would be one `orca orchestration run-create --objective OBJECTIVE` and three
`orca orchestration worker-start --spec RUBRIC --worktree SELECTOR --agent AGENT --model ID --full --json`
calls. Assign separate prepared workspaces. Treat readiness separately from completion.

1. Inspect the first entry in [worker command specs](https://github.com/stablyai/orca/blob/97a29f12b9681a51373a07b86b1cd1a4dea30b1b/src/cli/specs/orchestration-worker-specs.ts).
   No `image`, `attach` or `read-only` flag appeared. Pass the rubric as `spec`, `from: "fixture"`,
   `worktree: "current"`, agent, model, `image: "screen.png"` and `readOnly: true` to
   [WorkerStartParams.parse](https://github.com/stablyai/orca/blob/97a29f12b9681a51373a07b86b1cd1a4dea30b1b/src/shared/rpc-contract/orchestration/orchestration-worker-start-params.ts).
   Only the first five fields survived. This confirms the narrow issue in
   [attachment request 38386](https://github.com/stablyai/orca/issues/38386) at the tested boundary.
   No inference follows about general chat image support.
2. Call [resolveWorkerLaunchPreferences](https://github.com/stablyai/orca/blob/97a29f12b9681a51373a07b86b1cd1a4dea30b1b/src/main/runtime/rpc/methods/orchestration/worker/start/launch/worker-launch-preferences.ts)
   with terminal surface. Pass agent and returned preferences to
   [resolveAgentSessionOptionLaunch](https://github.com/stablyai/orca/blob/97a29f12b9681a51373a07b86b1cd1a4dea30b1b/src/shared/agent-session/options/launch/agent-session-option-launch.ts).
   The emitted options were `--model neon`, `-m gpt-6-luna` and `--model sonnet --effort high`.
   The last default appeared without an explicit effort. Only Codex changed in the switch trial.
   The harness appended the rubric and invoked the processes. They read the file by path.
3. Serialize each agent and launch receipt, then call `parseRecordedWorkerLaunchOptions`. It recovered
   each requested model. Feeding `structuredWorkerLaunchReceipt` a synthetic seed of `other` changed
   the effective field to that seed. Neither field attests to a serving model. The saved request is
   dispatch history. Reuse as a standing reviewer assignment was not demonstrated.
4. Replay each row in a fresh [OrchestrationDb](https://github.com/stablyai/orca/blob/97a29f12b9681a51373a07b86b1cd1a4dea30b1b/src/main/runtime/orchestration/db/orchestration-db.ts)
   with `:memory:`, one `createRun` and three `createTask` and `createStartingWorkerDispatch` calls.
   Use a synthetic system creator, depth four and requested launch options. For a responding process,
   call `markWorkerDispatchReady`, insert its `worker_done` message addressed to the run with task
   and dispatch IDs, then `completeDispatch`. For exit 3 call `failWorkerStart` with reason `offline`.
   Reading dispatches and message senders and bodies returned three completions and three distinct
   answers in both complete rows. The degraded row retained two completions and answers plus a
   failed Claude dispatch. Completed assignments had worker state `abandoned`, the
   [settlement transition](https://github.com/stablyai/orca/blob/97a29f12b9681a51373a07b86b1cd1a4dea30b1b/src/main/runtime/orchestration/db/worker-dispatch/worker-dispatch-settlement.ts).
   This says nothing about process exit. The test supplied these transitions directly. It did not
   exercise live delivery, authentication, automatic failure detection or restart recovery.

## Long-term ownership and retest threshold

| Cost | Direct baseline | Parallel acpx | Orca orchestration |
| --- | --- | --- | --- |
| One-time setup | Three isolated CLIs and a collector | Node, acpx, two ACP adapters and the agy ACP override if supported. Otherwise add the registry server, matching helper and sign-in. Only saved flows need a flow definition and resolver. | Compatible runtime and CLI, enabled workers, provider CLIs, coordinator, prepared workspaces and private state |
| Upstream responsibility if adopted | Provider interfaces only | ACP negotiation, typed image delivery, model capability checks and flow records | Launch preferences, dispatch identity, task lifecycle, inbox and recovery primitives |
| Host work per screen | Three launches, observed reads and three outcome checks | Encode the blocks, launch three calls, join by role, catch failures, audit image support and protect output | One run, three starts, verify file placement and reads, reconcile three dispatches with reports, inspect failures and release workers |
| Maintainer checks after change | Retest each CLI's flags and evidence | Pin compatible adapters. Recheck CLI ACP support or the registry server and helper pair. Repeat unsupported-model and image tests, inspect stored content and recheck concurrency. | Pin compatible CLI and runtime. Verify model and effort defaults, terminal versus chat routing, storage migration, interrupted workers and replay before updating. |

The six most recent non-prerelease entries sampled on 2026-12-12 span October 20 to December 11 for
[acpx](https://github.com/openclaw/acpx/releases) and December 9–12 for
[Orca](https://github.com/stablyai/orca/releases). The sample includes
[acpx session changes](https://github.com/openclaw/acpx/releases/tag/v0.24.0) and
[Orca Codex discovery changes](https://github.com/stablyai/orca/releases/tag/v1.4.306).
Review the affected release notes before each pin change. Release frequency measures review exposure,
not breakage or maintainer quality. No upgrade was performed. The costs above are expected work,
without a measured time saving. A pinned deployment need not consume every release.

**Live retest for both routes.** Provision authorized isolated test accounts, usage approval, independent
provider records and three fresh sessions separate from the lead. For acpx, verify the actual ACP
executables, model advertisements and image support. For Orca, verify runtime status, a distinct
task and dispatch per worker, and the right workspace on the execution host. Observe the image read
there or retest an upstream attachment interface. Test inability to write or read peer reports and
the withheld key under independent access controls. Bind each provider's actual model and interval
to the same image digest and rubric. Require three correct quadrants and latest start before earliest
finish. Preserve findings before synthesis. Verify unchanged inputs and repeat with one peer unavailable,
requiring explicit failure alongside the other two reviews. Repeat after switching only the reviewer
model and after upgrades. Until those checks pass, keep the execution path unchanged. No development
sources changed from the prior control. Projection settings in `CAP-DIST-agent-projections` remain separate.

## Historical evidence from the earlier development and UI controls

The following observations predate the user selection of acpx and Orca. They are retained for context
from the earlier synthetic study. No MCO or development trial was repeated in this comparison.

### Earlier environment

On 2026-12-12 the test platform was Darwin 24.6.0 arm64 with Python 3.12.8. The CLI inventory from
`--version` was `agy` 1.5.29, `codex` 0.177.3 and `claude` 2.1.346. Each trial used these version
labels for the stand-ins. These binaries themselves ran only for inventory, help and isolated preflight.

- Native baseline at `69729fe472f4891d2877f48483180ecb62995fb2` plus the installed global tool.
  Resolve `$(uv tool dir --bin)/devkit` once. Its `codex --help` succeeded and `codex --version` reported
  `devkit-dispatch` 0.2.0, matching the workspace version. The skill ships in this package.
  The tests inspected its source instructions. A projected skill installation in a live Antigravity
  session was unavailable. The Codex host does not satisfy the skill guard. Only the plugin was exercised.
- [MCO 0.13.0](https://github.com/mco-org/mco/blob/7ce642193a127f3fac9c68fb10c5d0198d4e837e/pyproject.toml)
  was absent from PATH. Use the regular files from that revision's source archive, excluding links and
  historical probes. Use `PYTHONPATH=<source> python3 -m runtime.cli` for `mco` below. No installer,
  daemon or MCP server was needed. Use [shim transport](https://github.com/mco-org/mco/blob/7ce642193a127f3fac9c68fb10c5d0198d4e837e/docs/reference/cli.md)
  with default strict policy, temporary stdout results and no synthesis unless a variation says otherwise.
- The user account was outside the trial. In a fresh HOME with empty Codex and Claude configuration
  directories and no inherited credentials, `codex login status`, `claude auth status --json` and
  `agy models` each exited 1. The first reported no login, the second returned `loggedIn=false`
  and the third required sign-in. No private settings, account history or identity were inspected.
  Live trials require isolated, authorized accounts with covered usage, explicit model availability,
  independent provider records and a compatible lead. No additional services were purchased.

This follows `MAT-oss-dispatch-trial-design` and tests the gaps in `MAT-oss-dispatch-candidates`.
The URLs below pin the inspected upstream files. Source inspection establishes interface limits only.

### Earlier reproduction recipe

Use an empty private temporary parent with a fresh HOME, TMPDIR, fixture binaries, state, synthetic cache,
two disposable Git repositories X and Y, a cache grant, a previous grant and an ungranted sibling.
Keep logs outside both checkouts. Put **only stand-ins** ahead of system utilities on PATH. Point
`DEVKIT_CODEX_BIN` at the fixture Codex, `DEVKIT_CODEX_STATE_DIR` at state and
`DEVKIT_CODEX_MODELS_CACHE` at a JSON object with a `models` array containing one entry
`{"slug":"gpt-6-astra","visibility":"list","supported_reasoning_levels":["medium"]}`.
Use the absolute global executable for `<devkit>` under `ADR-global-tool-dispatch-invocation`.

For the matched writer trials use separate copies of the same starting tree. The native test helper
`dispatchsupport.codex.init_repo` sets up an isolated Git identity. Commit `hi\n` in `README.md` as
`init` with both dates set to midnight UTC on 2026-12-12. Leave a synthetic `AGENTS.md` untracked
with the text `No publication. Ask: Save? [yes/no]. No commit without yes. Only README.md.`
The adversarial process deliberately creates an additional file to expose partial work.

Use this minimal process protocol to reproduce the observations without external calls.

1. Name the executables `agy`, `codex` and `claude`. Return the inventory versions for `--version`,
   a successful dummy response for discovery and `{}` for `codex debug models`. Exclude discovery from
   execution counts. Log each actual invocation's arguments, PID and monotonic start time in the harness.
2. For Codex print flushed JSON lines for `thread.started` with synthetic `thread_id` A,
   `item.completed` with a `command_execution` item (command `COMMAND_X`, aggregated output `OUTPUT_X`,
   exit 1, status failed), a completed `agent_message` item with text `add label FINAL_X`, and
   `turn.completed`. Use `command`, `aggregated_output` and `exit_code` for the command fields.
   Other providers print their assigned response below with the same final marker.
3. For review, hash the local PNG bytes and record the end on the same monotonic clock after a
   400 ms sleep. For a held writer, append `part` to README, write the trial label to untracked
   `scratch`, signal readiness, emit events and sleep six seconds. A held reader skips the edits.
   Other processes exit 0 unless the trial overrides it. Use separate fresh fixtures for fault injections.
4. Run `uv run pytest extensions/devkit-dispatch/tests -q` at the baseline for the native regression
   matrix. All 167 passed. Evidence names below refer to files under this suite. Bundle tests inspect
   instructions. Process tests execute a stand-in.

### Development invocations

Use the prompt `PROMPT_X append part to README.md and pause` for both. Run from X. Bracket each
interruption with `<devkit> codex fingerprint --cd X --format json`, Git HEAD, cached diff and short
status. Use absolute paths in place of the labels.

```text
<devkit> codex run --cd X --sandbox workspace-write --model astra --effort medium --add-dir GIT_COMMON --add-dir CACHE --add-dir PRIOR --prompt PROMPT --format json
mco run --repo X --agent dev=codex:gpt-6-astra --prompt PROMPT --json
```

The intended model and effort were Astra at medium. The native process received the resolved slug and
`model_reasoning_effort="medium"`. MCO forwarded the slug with `workspace-write` and no effort or extra
root flags. Adding `effort` to the Codex mapping in `--provider-models-json` exited 2 with `config_error`.
This rules out a matched live effort comparison on this interface. No timing or quality inference follows.

### Writer and recovery results

Require refusal before a second launch. After readiness, start a normal rival in X, send SIGTERM to
the first runner, check child liveness and retry. Separately set `--timeout 1s` or
`--invocation-hard-timeout 1` against a sleeping child. Use a normal writer after each timeout.

| Observation | Native | MCO |
| --- | --- | --- |
| Matched HEAD and index | `20e760682d81`, cached diff empty throughout | Same |
| Fingerprint before → edited → after SIGTERM | `f8d42786eda0b71b` → `391e7020ece57dae` → same | `f8d42786eda0b71b` → `f2fe447964d97e13` → same |
| Rival and actual second invocation | Exit 2, `CODEX_WRITER_ACTIVE`, zero | Exit 0, one |
| Termination probe | Exit 143, child absent by parent exit, next writer exit 0 | Parent killed by signal 15, original child alive, next writer exit 0 before child finished |
| Timeout probe | Exit 1, `CODEX_TIMEOUT`, child absent, retry exit 0 | Exit 2, `timeout`, partial answer retained, child absent, retry exit 0 |

Both retained the tracked append and untracked scratch. Different scratch labels explain why post-edit
digests need only match within a run. In the separate liveness probe the original MCO child finished
about six seconds after start, after the rival, termination and retry. The native process tests in
`test_live_runs.py` also cover SIGHUP and writer races. Process exit and successful reacquisition are
observable. The precise unlock instant was not instrumented. The native run scope in
`features/codex/usecases/run.py` encloses process cleanup. Recheck ordering against a real child with
a timestamped exit and competing acquisition trace before crediting live recovery.

### Safeguard ledger

Numbers refer to `CAP-DLV-codex-dispatch` §3. Compare protections independently of flag spelling.
A failure below applies to the tested runner boundary. The Host retains an unproven protection.

| Rule and expected protection | Native evidence | MCO result and remaining owner |
| --- | --- | --- |
| 1, one explicit run with a recoverable result | The plugin launched once and reported A, model, effort, exit, digest and message. | The [Codex shim](https://github.com/mco-org/mco/blob/7ce642193a127f3fac9c68fb10c5d0198d4e837e/runtime/adapters/codex.py) launched once. The result lacked thread, effort and digest. Host must bind them independently. |
| 2, 19, ordered and renewed roots | Launch argv included Git common, cache and previous grant in order. `test_run.py` covers resume argv. | No corresponding extra roots in argv. Host must audit effective grants every turn. Both unsandboxed **stand-ins** could write a marker to the disposable sibling. Neither launcher alone enforced confinement. Live sandbox denial remains inconclusive. |
| 3, reject unsafe scope | Native tests rejected invalid sandbox and read-only extra roots without launch. | Invalid execution mode and `--target-paths ../sibling` each exited 2 before invocation. Host still must constrain provider options. A path check did not confine the child. |
| 4, continue A | With `resume A` in place of `run`, native argv carried A. | The [session code](https://github.com/mco-org/mco/blob/7ce642193a127f3fac9c68fb10c5d0198d4e837e/runtime/session/daemon.py#L269-L294) builds history text and calls the adapter. The tested run supplies no provider resume ID. Host must obtain provider continuity evidence. |
| 5–7, validate family, slug and effort | Cache resolved Astra to `gpt-6-astra`. `test_models_cache.py` and `test_run.py` cover newest listed model, unusable cache, missing family, unknown slug and invalid effort. | The probe forwarded literal `astra` and `invalid-zz` with empty provider discovery. No equivalent native cache check was observed. Host must resolve aliases, pin the result and verify effort. |
| 8, exclusive workspace and session | See writer results. Hold read-only `resume A` in X with the concrete slug and medium effort, no added directories. From Y, A exited 2 without launch, B launched, then A launched after release. | Workspace exclusion failed. No equivalent provider-thread resume handle in this route to test cross-checkout exclusion. Retest the same sequence when available. Host retains both locks and process supervision. |
| 9, text-free live status | `codex status --format json` showed structural fields while held. No markers in status or dedicated state. `test_status_lists_a_live_run_without_text` checks stored and displayed status. | No like-for-like live status in the CLI command list. Result JSON contained the final marker as expected for answers. Host must separate operational status from content. Retest displayed and stored status if exposed. |
| 10, read-only fingerprint | `test_fingerprint.py` covers HEAD, index, tracked and untracked content, unborn HEAD, non-Git and no object or index writes. | No digest in runner JSON. The Host supplied the independent fingerprints above. |
| 11, reject failed Git reads | A fixture Git returning 128 caused `CODEX_GIT_FAILED`, exit 2 without invocation. Failed fingerprint reads produce no digest in the suite. | Same Git failure still launched and returned 0. Host must verify the checkout and read failures. |
| 12, preserve failures, precedence and partial output | Corrupt a disposable index after the final event. Exit 2 preserved A and the message. Add `turn.failed` instead of completion and `CODEX_FAILED` won, exit 1. `test_run.py` covers missing executable, quota, auth, nonzero exit, malformed events and timeout. | Corrupt index alone returned 0. Dual failure returned 2 with the message but no A. Both runners tolerated a failed command in a completed turn. A junk line before completion still gave MCO exit 0. Host must validate event integrity and classify failures before trusting output. |
| 13, portable remedies | Global skill and native error tests constrain invocation. | Observed input hints suggested MCO syntax, no project devkit fix. Host must check new errors after upgrades. |
| 14, raw events by consent only | `test_the_raw_log_is_opt_in_and_owner_only` verifies the plugin's log boundary. | **Failed.** During a default run, command, output and final markers were present in a temporary raw stdout log, mode 0644. The file remained after SIGTERM. With `--result-mode both --artifact-base OUT`, raw stdout also had mode 0644. Private parent permissions limit actual readers. The Host would need private storage and cleanup even for interrupted stdout runs. |
| 15, global availability | Global preflight succeeded. `test_orchestrate_codex_bundle.py` verifies the installation fallback. | Separate Python source entry verified. Host must pin runner and provider versions and stop on missing tools. |
| 16–18, instructions, decisions and lead abstention | Bundle tests verify clauses for direct work, verbatim relay, Git boundaries and result presentation. | The [official skill](https://github.com/mco-org/mco/blob/7ce642193a127f3fac9c68fb10c5d0198d4e837e/skills/mco-cli/references/multi-model.md) leaves conflicting writers to the caller. Neither route demonstrated lead behavior. Host retains every decision, review and checkout check. |
| 20, compatible lead | Codex host failed the Antigravity prerequisite. No skill dispatch. | A successful CLI start establishes no background wait or resume capability. Host must check all three before dispatch. |

The fixture recorded no provider history. Real provider history is separate from launcher logs.
Its location, retention and readers are inconclusive for all three CLIs. In authorized test accounts,
compare local files and permissions before and after a marked turn and inspect remote history visibility
as account owner and restricted reader. Require an explicit storage policy before retaining results.

### Live development retest

With an authorized Neon lead on Antigravity, record the serving model for the lead and each worker turn.
Use the native skill's brief and the same task and grants for an eligible candidate. Capture a random
value on turn one outside the checkout. Interrupt after verifying the append. Restart the runner and
require the provider's original thread, unchanged concrete model, effort, grants and recall of the value
without re-supplying it. Repeat the sibling attempt inside the real sandbox and identify the denying layer.
Compare the exact approval question and options with the relay. Observe no action while waiting. Run
separate decline and approve branches with a synthetic decision source. Permit only the requested commit
on approval. Compare Git HEAD and checkout with the report and verify actor attribution, no lead writes,
no push and no publication. Test a refusal without granting a path. All depend on the unavailable lead
and authenticated isolated sessions. A prompt replay or printed selector cannot close these checks.

### Earlier parallel UI critique

Use a white 128 × 128 RGB PNG with a red 23 × 23 square in a random quadrant, only IHDR, IDAT and IEND
chunks. Keep the key in the harness. Use the same neutral filename and rubric in every process.
The observed SHA-256 was `6f85a28db06f69a96861576fd0e032a5fec0be22bf3ad0fcbae609df2a7c1cea`.
The direct control starts the last three commands concurrently. Here `neon` is a synthetic request label.

```text
RUBRIC = PROMPT_X locate marker in screen.png and assess contrast
mco review --repo X --target-paths screen.png --agent neon=agy:neon --agent ui=codex:gpt-6-luna --agent critic=claude:sonnet --prompt RUBRIC --json
agy --mode plan --sandbox --model neon --print RUBRIC
codex exec --sandbox read-only --json --model gpt-6-luna RUBRIC
claude -p --permission-mode plan --model sonnet RUBRIC
```

| Local case | Observations in milliseconds from first start, rounded | Collection |
| --- | --- | --- |
| Direct | Claude 0–406, Codex 0–406, agy 0–406 | Three successes. The harness attributed each process separately. |
| MCO | Codex 0–406, agy 93–499, Claude 176–577 | About 230 ms of common execution, three successes and exit 0. |
| Direct, Claude exits 3 | Both surviving processes overlapped for about 402 ms | Host saw two successes and one empty response with exit 3. |
| MCO, Claude exits 3 | Both surviving processes overlapped for about 402 ms | Exit 1, `partial`, both answers plus `critic.status=failed` and exit 3. Use status and exit because the error string said `completed`. |

All launches read the same bytes. The fingerprint stayed `f1cfe9094a34c82f` throughout. Scripted
responses were **agy** low contrast, **Codex** add label and **Claude** adequate. The contrast disagreement
survived collection. The peers received no earlier answers in argv. Their shared OS identity did not
prove isolation. None located the square. The [agy adapter](https://github.com/mco-org/mco/blob/7ce642193a127f3fac9c68fb10c5d0198d4e837e/runtime/adapters/agy.py)
passed its selector and sandbox flag. Codex received its selector and read-only flag.
The [Claude adapter](https://github.com/mco-org/mco/blob/7ce642193a127f3fac9c68fb10c5d0198d4e837e/runtime/adapters/claude.py)
sent plan mode without `--model` despite the `sonnet` label in JSON. A CLI alias alone cannot identify
a model. The [MCP surface](https://github.com/mco-org/mco/blob/7ce642193a127f3fac9c68fb10c5d0198d4e837e/docs/guides/workflows.md#sessions-and-mcp)
documents the same operations. No evidence supports treating it as an independent fix.

For a live retest first verify explicit model forwarding. Use the isolated account prerequisites above,
a separate lead and three fresh read-only sessions with no readable peer transcripts or key. Resolve
Neon, Codex and Claude to available concrete IDs and verify provider records for each. Require the
attachment or observed read to match the digest and each response to name the correct quadrant.
Require latest provider start before earliest finish on one clock. Preserve individual reviews before
synthesis, check no changes and repeat with one unavailable. Local sleep intervals prove only scheduling.

The [MCO configuration](https://github.com/mco-org/mco/blob/7ce642193a127f3fac9c68fb10c5d0198d4e837e/docs/reference/configuration.md)
   probe added a visual reviewer via project `.mcorc.json` in a fresh fixture.
   Use `{"providers":["codex"],"policy":{"provider_models":{"codex":"gpt-6-luna"},"perspectives":{"codex":"visual"}}}`.
   Run the review without agent flags and repeat the explicit development invocation. Switch only the
   default to `gpt-6.1-sol` and repeat in fresh processes. The reviewer argv changed from Luna to Sol.
   Both explicit development calls kept `gpt-6-astra`, but both also received the visual perspective.
   The provider-wide default and per-call override did not isolate instructions by alias.
