// In-process acpx 0.24 turn double. All scenario controls are local to the test fixture.
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { existsSync } from "node:fs";
import { mkdir, readdir, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { setTimeout as delay } from "node:timers/promises";

async function barrier() {
  const path = join(process.env.HOME, "barrier");
  await mkdir(path, { recursive: true });
  await writeFile(join(path, randomUUID()), "");
  for (let i = 0; i < 500; i++) {
    if ((await readdir(path)).length >= 3) return;
    await delay(10);
  }
  throw new Error("peers never overlapped");
}

export function createAcpRuntime(options) {
  console.log("private-marker runtime log");
  console.error("private-marker diagnostic");
  assert.equal(options.permissionMode, "deny-all");
  assert.equal(options.nonInteractivePermissions, "deny");
  assert.equal(options.fs, false);
  assert.equal(options.terminal, false);
  assert.deepEqual(options.mcpServers, []);
  const { cwd, onAcpMessage: observe } = options;
  let handle, agent, argv, backend, resumed, prompt;
  let model = null;
  const update = (update, sessionId = backend) =>
    observe("inbound", { method: "session/update", params: { sessionId, update } });
  const chunk = (text, sessionId) =>
    update({ sessionUpdate: "agent_message_chunk", content: { type: "text", text } }, sessionId);

  return {
    async ensureSession(input) {
      assert.equal(input.mode, "persistent");
      assert.equal(input.cwd, cwd);
      agent = input.agent;
      argv = options.agentRegistry.resolve(agent);
      assert.deepEqual(options.agentRegistry.list(), [agent]);
      options.processLifecycle.onBeforeSpawn({ command: argv[0], args: argv.slice(1), cwd });
      resumed = input.resumeSessionId !== undefined;
      assert.equal(await options.sessionStore.load(input.sessionKey), undefined);
      if (input.resumeSessionId === "no-resume" || (resumed &&
          existsSync(join(process.env.HOME, "no-resume-" + input.resumeSessionId)))) {
        throw new Error("private-marker session failure");
      }
      backend = input.resumeSessionId ?? randomUUID();
      if (backend === "mismatch") backend = "other";
      if (backend === "missing") backend = undefined;
      handle = { sessionKey: input.sessionKey, backendSessionId: backend, agentSessionId: "wrong" };
      await options.sessionStore.save({ acpxRecordId: input.sessionKey, backend });
      chunk("private-marker history");
      return handle;
    },
    async setModel(input) {
      assert.equal(input.handle, handle);
      if (input.model === "unsupported") throw new Error("private-marker model failure");
      model = input.model;
    },
    startTurn({ handle: current, text, attachments, requestId, mode, timeoutMs }) {
      assert.equal(current, handle);
      assert.equal(requestId, handle.sessionKey);
      assert.equal(mode, "prompt");
      assert.equal(timeoutMs, options.timeoutMs);
      assert.equal(prompt, undefined);
      prompt = text;
      let cancel, drained;
      const cancelled = new Promise((resolve) => { cancel = resolve; });
      const consumed = new Promise((resolve) => { drained = resolve; });
      const result = (async () => {
        assert.equal((await options.sessionStore.load(requestId)).backend, backend);
        chunk("setup");
        observe("outbound", { method: "session/prompt", id: 0, params: { sessionId: backend } });
        chunk("other peer", "unrelated");
        update({ sessionUpdate: "agent_thought_chunk", content: { type: "text", text: "private-marker" } });
        observe("inbound", { id: 1, result: { stopReason: "cancelled" } });
        if (text === "barrier") await barrier();
        if (text === "unsupported-resume") await writeFile(join(process.env.HOME, "no-resume-" + backend), "");
        if (text === "offline" || (text === "barrier" && agent === "claude")) {
          return { status: "failed", error: { message: "private-marker failure" } };
        }

        let stopReason = "end_turn";
        const tool = (rawOutput, content = [], status = "completed") =>
          update({ sessionUpdate: "tool_call_update", status, rawOutput, content });
        const image = { type: "image", mimeType: "image/png", data: attachments[0]?.data };
        if (text === "partial") {
          chunk("partial");
          await cancelled;
          stopReason = "cancelled";
        } else if (text === "image") {
          update({ sessionUpdate: "agent_message_chunk", content: image });
        } else if (text === "file" || text === "stale") {
          const path = join(process.env.DISPATCH_OUTPUT_DIR, "output.txt");
          if (text === "file") await writeFile(path, "fresh");
          tool({ path });
        } else if (text === "artifacts") {
          tool({ path: "ignored" }, [], "in_progress");
          tool({ result: "not an image" }, [{ type: "content", content: { type: "text", text: "ignored" } }]);
          tool({ path: "report.txt" }, [{ type: "content", content: image }]);
          tool({ savedPath: "render.png", result: "" });
          tool({ data: "YQ==" });
          tool({ base64: image.data });
          tool({ result: "iVBORw==" });
          tool({ data: null });
          update({ sessionUpdate: "agent_message_chunk", content: { ...image, mimeType: "image/jpeg" } });
        } else if (text === "left" || text === "right") {
          chunk(text);
        } else if (text !== "empty") {
          chunk(JSON.stringify({
            agent, argv, cwd, model, text, attachments, backend, resumed,
            pi: process.env.PI_ACP_PI_COMMAND ?? null, codex: process.env.CODEX_PATH ?? null,
            ...(text === "barrier" ? { opinion: agent === "pi" ? "left" : "right" } : {}),
          }));
        }

        observe("inbound", { id: text === "unmatched" ? "0" : 0, result: { stopReason } });
        if (text !== "unmatched") chunk("after reply");
        await consumed;
        if (text === "failed") return { status: "failed", error: { message: "private-marker error" } };
        return { status: stopReason === "cancelled" ? "cancelled" : "completed", stopReason };
      })();
      return {
        promptStarted: text === "unwritten" ? Promise.reject(new Error("private-marker")) : Promise.resolve(),
        events: (async function* () {
          yield { type: "text_delta", text: "duplicate" };
          drained();
        })(),
        result,
        async cancel() { cancel(); },
      };
    },
    async shutdown() {
      if (prompt === "shutdown-failure") throw new Error("private-marker shutdown failure");
    },
  };
}
