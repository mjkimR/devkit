// One process, one persistent ACP session, one turn. Only the owner speaks on stdio.
import { createInterface } from "node:readline";
import { pathToFileURL } from "node:url";

const write = process.stdout.write.bind(process.stdout);
process.stdout.write = process.stderr.write = () => true;
const send = (message) => write(JSON.stringify(message) + "\n");
const invalid = () => send({ type: "artifact", kind: "invalid" });

function candidate(field, value, image) {
  if (typeof value !== "string" || !value) return invalid();
  const kind = image || (field === "path" && /\.png$/i.test(value)) ? "image" : "file";
  send({ type: "artifact", kind, [field]: value });
}

function content(block, assistant) {
  if (assistant && block?.type === "text" && typeof block.text === "string") {
    send({ type: "text", text: block.text });
  } else if (block?.type === "image") {
    if (block.mimeType !== "image/png") return invalid();
    candidate("data", block.data, true);
  } else if (block?.type === "resource_link" || block?.type === "resource") {
    invalid();
  }
}

function observeUpdate(update) {
  if (update?.sessionUpdate === "agent_message_chunk") return content(update.content, true);
  if (!["tool_call", "tool_call_update"].includes(update?.sessionUpdate) || update.status !== "completed") return;
  if (Array.isArray(update.content)) {
    for (const part of update.content) {
      if (part?.type === "content") content(part.content, false);
    }
  }
  const raw = update.rawOutput;
  if (!raw || typeof raw !== "object") return;
  const image = raw.kind === "image" || raw.mimeType === "image/png";
  for (const field of ["path", "savedPath"]) {
    if (Object.hasOwn(raw, field)) candidate("path", raw[field], image);
  }
  if (Object.hasOwn(raw, "data")) candidate("data", raw.data, image);
  if (Object.hasOwn(raw, "base64")) candidate("data", raw.base64, true);
  if (raw.result && (image || /^iVBOR/.test(raw.result))) candidate("data", raw.result, true);
}

// acpx observes outbound requests before writing. Check promptStarted and result separately.
function promptWindow() {
  let backend, id, reason, failed = false;
  return {
    open(session) {
      backend = session;
    },
    observe(direction, message) {
      if (!backend || failed) return;
      const { method, params } = message;
      if (direction === "outbound" && method === "session/prompt") {
        if (id !== undefined || params?.sessionId !== backend || message.id == null) failed = true;
        else id = message.id;
      }
      if (direction !== "inbound" || id === undefined || reason !== undefined) return;
      if (method === "session/update" && message.id === undefined && params?.sessionId === backend) {
        observeUpdate(params.update);
      } else if (method === undefined && message.id === id) {
        reason = message.result?.stopReason;
        if (message.error || !reason) failed = true;
      }
    },
    assertActive() {
      if (failed) throw new Error();
    },
    matches(result) {
      return !failed && ["end_turn", "max_tokens", "max_turn_requests", "refusal", "cancelled"].includes(reason)
        && result.stopReason === reason && result.status === (reason === "cancelled" ? "cancelled" : "completed");
    },
  };
}

function runtimeOptions(request, window) {
  const records = new Map();
  let launched = false;
  return {
    cwd: request.cwd,
    timeoutMs: request.timeout * 1000,
    permissionMode: "deny-all",
    nonInteractivePermissions: "deny",
    fs: false,
    terminal: false,
    mcpServers: [],
    verbose: false,
    agentRegistry: {
      list: () => [request.agent],
      resolve(agent) {
        if (agent !== request.agent) throw new Error();
        return [...request.argv];
      },
    },
    processLifecycle: {
      onBeforeSpawn({ command, args, cwd }) {
        // Reject implicit probes, command substitutions and reconnects.
        const argv = [command, ...args];
        if (launched || cwd !== request.cwd || argv.length !== request.argv.length
            || argv.some((arg, i) => arg !== request.argv[i])) throw new Error();
        launched = true;
      },
    },
    sessionStore: {
      async load(key) { return records.get(key); },
      async save(record) { records.set(record.acpxRecordId, record); },
    },
    onAcpMessage: window.observe,
  };
}

async function drain(events) {
  // Only the wire observer contributes answer text and artifacts.
  for await (const _ of events) {}
}

const input = createInterface({ input: process.stdin, crlfDelay: Infinity });
const lines = input[Symbol.asyncIterator]();
let turn;
let cancelled = false;

function cancel() {
  if (cancelled) return;
  cancelled = true;
  if (turn) turn.cancel().catch(() => {});
}

async function run() {
  let runtime;
  let code = "DISPATCH_SETUP";
  try {
    const request = JSON.parse((await lines.next()).value);
    const { createAcpRuntime } = await import(pathToFileURL(request.runtime).href);
    const window = promptWindow();
    runtime = createAcpRuntime(runtimeOptions(request, window));
    code = request.backend === null ? "DISPATCH_TRANSPORT" : "DISPATCH_SESSION";
    const handle = await runtime.ensureSession({
      sessionKey: request.attempt_id,
      agent: request.agent,
      cwd: request.cwd,
      mode: "persistent",
      ...(request.backend === null ? {} : { resumeSessionId: request.backend }),
    });
    const backend = handle.backendSessionId;
    if (typeof backend !== "string" || !backend.trim() || (request.backend !== null && backend !== request.backend)) {
      return { type: "error", code: "DISPATCH_SESSION" };
    }
    if (request.model !== null) {
      code = "DISPATCH_MODEL";
      await runtime.setModel({ handle, model: request.model });
    }
    code = "DISPATCH_TRANSPORT";
    send({ type: "ready", backend });
    const gate = await lines.next();
    if (gate.done || JSON.parse(gate.value).type !== "go") return { type: "error", code: "DISPATCH_STOPPED" };
    window.open(backend);
    turn = runtime.startTurn({
      handle,
      mode: "prompt",
      requestId: request.attempt_id,
      text: request.prompt,
      attachments: request.images.map((data) => ({ mediaType: "image/png", data })),
      timeoutMs: request.timeout * 1000,
      assertActive: window.assertActive,
    });
    // The only remaining control is cancellation. EOF means our owner disappeared.
    lines.next().then(cancel, cancel);
    const [result] = await Promise.all([turn.result, turn.promptStarted, drain(turn.events)]);
    if (!window.matches(result)) return { type: "error", code };
    return { type: "done", stopReason: result.stopReason };
  } catch {
    return { type: "error", code };
  } finally {
    turn = undefined;
    input.close();
    await runtime?.shutdown();
  }
}

process.stdout.on("error", cancel);
const terminal = await run().catch(() => ({ type: "error", code: "DISPATCH_TRANSPORT" }));
process.exitCode = terminal.type === "done" ? 0 : 1;
send(terminal);
