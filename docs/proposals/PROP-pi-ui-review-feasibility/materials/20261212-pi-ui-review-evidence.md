---
id: MAT-pi-ui-review-evidence
title: Starting evidence for the offline Pi comparison
summary: "The earlier review control and a credential-free Pi probe identify where to measure input, output and native tool provenance. Adapter documentation identifies candidates for pinned source checks."
created_at: 2026-12-12
---

# [MAT-pi-ui-review-evidence] Starting evidence for the offline Pi comparison

## Controls and probe boundaries

At `b9438f0c1db584f77fed39e56be8386088c32d95`, `MAT-oss-dispatch-results` lines 22–36 and 65–121
record acpx 0.24.0 and Orca 1.4.307. The CLI `compare` control serialized three peers.
Concurrent `exec` fixtures saw the same bytes without a local screenshot. The Host joined their outputs.
Orca stored attributed states, while stand-ins read files. A shared OS identity could read peer files.
The two scouts identified separate tests for transport, failure attribution and native tool provenance.
Neither control verified serving models, understanding, real agents' isolation or image generation.

| Route | First useful observation | What still needs proof |
| --- | --- | --- |
| acpx with Pi, Codex and Antigravity | The [registry](https://github.com/openclaw/acpx/blob/main/docs/agents.md) names `pi-acp` and `@agentclientprotocol/codex-acp`. The historical default Antigravity helper differs from an `agy acp` override. | Resolve exact adapter versions and underlying runtimes. Observe a decoded prompt downstream of the adapter or identify the last measured hop. An ACP fixture alone bypasses the adapter. |
| Pi SDK | The [session factory](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/sdk.md) can discover resources, credentials, tools and persistent state. | Supply isolated dependencies. Inspect the effective tool set, prompts and per-session history at a fake model boundary. |
| Direct pi-ai | The [image generation section](https://github.com/earendil-works/pi/blob/main/packages/ai/README.md#image-generation) separates chat image input from `generateImages`. | Capture the actual serialized chat request at an injected transport. Check image output separately against known fixture bytes. |

## Host observations on 2026-12-12

The Host supplied these credential-free observations. Planning did not rerun them.

- `agy` 1.5.30 advertised ACP in `agy acp --help`. `codex-cli` 0.177.3 returned
  `image_generation stable true` from `codex features list`. Neither command executed a tool.
- In Node, Pi 1.6.0 `builtinModels().getModelsOfType('image')` yielded 74 entries, all OpenRouter.
  Counts for `openai-codex`, `google` and `openai` were zero in this static inventory.
  Dynamic providers, extensions and CLI tools fall outside that count.
- With `builtinModels().generateImages`, fake credentials, injected fake fetch and `maxRetries: 0`,
  both OpenRouter IDs `google/gemini-3.1-flash-image` and `openai/gpt-image-2` returned `stop`
  and one matching image block for a `data:image/png;base64` fixture. URL-only results returned
  `stop` with zero image blocks. Without auth the call errored before fetch. This measures parsing.
  No real generation, entitlement or price follows from it.

## Which component supplies the tool?

- [Codex ACP item mapping](https://github.com/agentclientprotocol/codex-acp/blob/main/docs/air-extensions.md)
  describes `imageGeneration` content or a resource link and a client-specific raw result variant.
  Check the actual client negotiation and output mode. The [OpenAI API tool](https://developers.openai.com/api/docs/guides/tools-image-generation)
  is a separate comparison. [pi-everyday](https://pi.dev/packages/pi-everyday?name=spec) advertises
  use of local Codex for image generation. Trace its command, auth owner and output handling in source.
- [Google's ACP server](https://antigravity.google/docs/cli/acp/) uses CLI tools, settings and sign-in.
  [Google's hooks](https://antigravity.google/docs/hooks/) describe `generate_image`.
  Verify the specific generator, mode and output path before crediting Nano Banana.
- The Host inspected [pi-antigravity 0.17.0](https://github.com/Rahularya01/pi-antigravity/tree/c888ef63f7027cffa2480c7380b2e81601ad4e7b)
  (`package.json` lines 2–3). [Process startup](https://github.com/Rahularya01/pi-antigravity/blob/c888ef63f7027cffa2480c7380b2e81601ad4e7b/src/acp/process.ts#L47)
  selects `agy acp --stdio`. [Task handling](https://github.com/Rahularya01/pi-antigravity/blob/c888ef63f7027cffa2480c7380b2e81601ad4e7b/src/acp/tasks.ts#L424-L548)
  defaults to `.pi/generated-images/` and instructs an `image-generator` subagent. Verify the wiring
  of `/antigravity.image` and `generate_image` against that revision. Public README snapshots differed
  on direct endpoint use. Use pinned source for mechanism claims.

The links to moving documentation identify questions for Development. Preserve exact package, source
revision or access date and distinguish documented capability from observed behavior in the report.

### Host package checks

The Host also inspected public npm versions and revisions. Use these to test the moving references above.

| Package | Revision and source observation |
| --- | --- |
| `pi-acp` 0.0.36 | `0f7cafcf761949d6b9a5d2d8e9a4d90a279066f1`. Check compatibility with acpx 0.24.0 and identify its actual Pi dependency. |
| `@agentclientprotocol/codex-acp` 2.14.0 | `4cbb1beb6f8daf675c4b79fb79123994db70b593`, `src/tool-calls/reporters/ImageGenerationReporter.ts` lines 56–94. Nonempty results yield inline PNG. Standard raw output carries `savedPath` when present. The reporter filters a path-only resource link. Replay that case separately. |
| `pi-everyday` 0.4.4 | `e90841d9fb79e1acb230cdb2b6a3a34310180481`, `skills/codex-image-gen/scripts/run.mjs` lines 17, 48, 180–181 and 267. The script invokes `codex exec`. The default `maxSubmissions` of three warrants checking retry cost and duplicate output. |
