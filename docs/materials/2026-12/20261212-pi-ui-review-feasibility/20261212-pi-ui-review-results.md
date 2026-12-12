---
id: MAT-pi-ui-review-results
title: Pi for concurrent screenshot reviews and native image tools
summary: "acpx delivered an image through two real Pi adapters to a synthetic backend. Direct pi-ai sent the smallest review context. Only two of four successful ACP image completions yielded the expected bytes."
created_at: 2026-12-12
---

# [MAT-pi-ui-review-results] Pi for concurrent screenshot reviews and native image tools

**For independent agents, test three concurrent acpx exec calls next.** Use explicit local argv for
each adapter. Pi needs a separate `pi` installation. Codex ACP normally starts its bundled Codex.
Set `CODEX_PATH` to reuse a particular installed CLI. Choose `agy acp` explicitly to reuse
Antigravity CLI. Its separate default helper has different prerequisites.

**For one rubric and three models, start with direct pi-ai.** It kept exactly the requested system
text. Choose the SDK if Pi history, queued turns or extensions justify maintaining a session per
reviewer. The SDK appended the working directory even after an instruction override. A Pi model
login does not bring along the corresponding CLI tools.

**If native generation is mandatory, no route qualifies on this evidence.** The strongest Codex
candidate is Codex ACP with its image event mapping. For Antigravity, try its CLI server and verify
the actual generator. Requiring both favors separate CLI-backed sessions. Only two of four successful
synthetic ACP completions yielded the expected bytes. A Pi OpenRouter request is a separate API
operation even when the model name sounds familiar.

These are candidates for a separately authorized test. No real agent, account, live model, paid call
or actual generation was used. No adoption decision follows.

## What crossed each boundary

The historical `MAT-oss-dispatch-results` comparison at `b9438f0c` recorded serial acpx `compare`,
overlapping host-started `exec` peers and Orca dispatch with a separate image read. The planning
baseline `MAT-pi-ui-review-evidence` recorded CLI advertisements and Pi API parsing. This study based on
`401d371d` adds an observed Pi adapter hop, matched provider payloads and artifact recovery.
`MAT-pi-ui-review-feasibility-moonshot` motivated the per-attempt checks.

| Role and exact scripted text | acpx request → last measured receiver | SDK and direct request → intercepted OpenRouter JSON |
| --- | --- | --- |
| A `low contrast` | `mock/pi` → RPC `set_model` provider `mock` and ID `pi` | `openai/gpt-4o-mini` → same |
| B `adequate` | `neon` → Antigravity substitute `session/set_model` | `openai/gpt-4o` → same |
| C `add label` | `gpt-6-luna` → Codex substitute `session/set_model` | `openai/gpt-4.1-mini` → same |

Each row applies to every attempt below except the explicit failures. These IDs test forwarding.
No serving model was observed. Each OS process got a fresh private home, state and empty input
directory. The driver supplied role, case and local fixture inputs. The common code contains the
scripts. No request carried another reviewer's history, answer or the randomly selected coordinates.
No scripted answer located the marker. This tests transport and scheduling only.

- **acpx 0.24.0.** Real `pi-acp` 0.0.36 advertised image prompts over ACP 1, accepted
  `session/set_config_option` and translated the prompt into RPC `message` and `images`.
  The stand-in logged both. The other two fixtures answered ACP directly. The client advertised
  filesystem read/write and terminal as false. Startup also produced an `agent_message_chunk`
  containing the simulated Pi version before `session/prompt`. Count answer chunks only during the
  prompt. A separate `pi-acp` 0.0.33 control also passed (402 ms, exit 0, leading newline chunk).
  No actual agent's system text, tools, history or downstream provider receipt was visible.
- **Pi SDK 1.6.0.** Each in-memory session started with zero messages and active tools. The
  serialized roles were system and user. The session ended with system, user and assistant roles,
  including on errors. Despite disabling resource discovery and overriding the system text,
  the wire contained `Review only.` plus two newlines and a `<cwd>` block with the absolute input
  directory. Use neutral paths or inspect and normalize the final provider payload if exact system
  equivalence matters. See `dist/core/system-prompt.js:109` in the pinned package.
- **Direct pi-ai 1.6.0.** The same two wire roles with exactly `Review only.` as system content.
  Both Pi paths sent zero tools. Each intercepted request carried the same user text and data URL.
  We injected fetch at the provider boundary and kept real serialization and reply parsing.
  The SDK probe also redirected the runtime's stream method to inject that transport.

### Attempt ledger

Intervals in ms use Node `process.hrtime.bigint()` on one machine, relative to the first post-decode
start per row. A normal interval ends just before emitting the scripted text. Success means exactly
the role's answer above and ACP `end_turn` with exit 0 or Pi `stop`. Each row is a fresh batch.
The retry replaces C after both failures. All three full batches satisfied
latest start before earliest finish. The 400 ms synthetic holds cannot rank performance.

| Route and attempt | A | B | C | Common interval among completed reviewers |
| --- | --- | --- | --- | --- |
| acpx full | 153–554 | 0–401 | 0–401 | 248 ms |
| acpx down | 102–502 | 0–402 | offline, exit 1 | 300 ms |
| acpx delayed | 99–500 | 0–402 | starts 0, timeout exit 3 | 303 ms |
| acpx retry | — | — | 0–402 | single |
| SDK full | 0–402 | 0–402 | 0–402 | 402 ms |
| SDK down | 0–401 | 0–401 | error 403 | 401 ms |
| SDK delayed | 0–401 | 0–402 | 0–928 cancelled | 401 ms |
| SDK retry | — | — | 0–401 | single |
| direct full | 0–402 | 1–403 | 1–403 | 401 ms |
| direct down | 0–402 | 0–400 | error 403 | 400 ms |
| direct delayed | 0–400 | 0–400 | 0–954 cancelled | 400 ms |
| direct retry | — | — | 0–401 | single |

The expected rubric was `Locate the marker in screen.png and assess contrast`. The PNG SHA-256
was `2251050449ff6dc75d0eabd9f5ac4bbf4f82a3bdce5cbf1a8e04e602c89d6fde`.
All nine ACP/RPC prompt receipts and all twenty Pi wire bodies matched. The additional 0.0.33
control matched too. The two 403 handlers returned before the timed canary step. All 27 timed
matrix receivers plus the extra control got `EACCES` creating `canary`. All 31 review input
directories stayed empty. Mode 0555 denied direct writes. The shared owner could change it and read
sibling paths. Neither client flags nor session separation establish hostile peer isolation.

For ACP, offline at `session/new` returned −32000 before model selection or prompt delivery.
The CLI's `--timeout 1` produced −32070 `TIMEOUT` with unknown session ID. No `session/cancel`,
finish or answer appeared for the 3 s sleeper. Provider cancellation remains unknown. For both
Pi clients the 403 and `aborted` were assistant results with no text, even though the Node
process exited 0. A 1 s timer armed before prompt or completion called `session.abort()` or
`AbortController.abort()`. The fake fetch saw cancellation within 1 ms of each call.
The terminal offline error and 403 responses left no outstanding request to cancel.
All six affected batches preserved A and B separately. Each replacement C succeeded. On each route the caller replayed
one stale token from the offline attempt and one from the timeout after retry. It rejected all six
and accepted only the current attempt's `add label`. This tests the caller's directory-token guard.
No old peer actually returned a late answer.

## Native generation by route

Here **unavailable** means that the tested interface provides no native execution path.
**Unadvertised** means the integration did not establish the named tool for that mode.
**Auth blocked** applies only to the no-credential API fixtures. For real accounts, availability,
execution, quota and model identity are **unknown**. Source observations below use the pinned
packages in the reproduction section. Neither third-party image extension was installed or run.

| Route | Codex imagegen | Antigravity Nano Banana |
| --- | --- | --- |
| acpx | Candidate via Codex ACP → Codex app-server. Require a matching native item and recovered bytes from that binary and login. | Candidate via `agy acp`. Nano Banana identity unadvertised in the reviewed ACP contract. Require CLI tool or subagent trace, generator ID and verified output. |
| Pi SDK | Unavailable with tools disabled. A separate execution environment could expose the pi-everyday skill. Require a matching Codex rollout and delivered file before crediting that bridge. | Unavailable with tools disabled. Test the pi-antigravity extension only in a separate tool-enabled session. Require helper trace, generator ID and fresh matching bytes. |
| Direct pi-ai | No built-in CLI runner. Caller would have to implement external execution and bind a native item to its bytes. An API image response alone fails that requirement. | No built-in CLI runner. Caller would have to supervise agy, prove which generator ran and recover the file. A Gemini model ID alone fails that requirement. |

### What would actually launch

1. **Codex.** In [acpx's registry](https://github.com/openclaw/acpx/blob/1e3a7298508e0e858d510fab873ecdfb5ad2d97e/src/agent-registry.ts)
   the package launcher permits `@agentclientprotocol/codex-acp@^1.1.5`. The matching stable npm
   release checked was [1.13.1](https://github.com/agentclientprotocol/codex-acp/tree/b1b8490cd165c18626dc3fe83836cdacdef94cd3).
   [2.14.0](https://github.com/agentclientprotocol/codex-acp/tree/4cbb1beb6f8daf675c4b79fb79123994db70b593)
   needs explicit selection. Installed argv can differ. Their package dependencies respectively
   specify `@openai/codex` `^0.156.1` and `^0.176.0`. Both READMEs document `CODEX_PATH`.
   For 2.14.0 see `dist/index.js:28810–28815,62095–62119`. Neither range selects the
   host inventory's 0.177.3. Pin and verify the launched binary even if a global CLI exists.
   [Codex authentication](https://developers.openai.com/codex/auth/) distinguishes ChatGPT plan
   access from metered API keys. The adapter supports both. Check the actual Codex home and
   selected account before assuming reuse. The prior `image_generation` feature listing alone
   proves no invocation.
2. **Codex output.** An app-server `imageGeneration` item maps to an ACP tool start and update.
   [2.14.0 reporter](https://github.com/agentclientprotocol/codex-acp/blob/4cbb1beb6f8daf675c4b79fb79123994db70b593/src/tool-calls/reporters/ImageGenerationReporter.ts)
   can supply inline PNG content from `result`. Its standard output filters the path-only resource
   link but retains `rawOutput.savedPath` if present. The acpx initialization observed here lacked
   the JetBrains Air metadata tested at `dist/index.js:33369`. Do not count on Air-specific output.
   Version 1.13.1 also maps bytes and a raw path (`dist/index.js:28731–28762`).
   Codex controls a native saved file. The consumer still needs access to that filesystem or must
   save returned bytes. Neither Codex adapter executed in this study.
3. **Antigravity.** The [default helper](https://github.com/openclaw/acpx/blob/1e3a7298508e0e858d510fab873ecdfb5ad2d97e/agents/Antigravity.md)
   uses `agy_acp_server.par` on macOS with separate helper and sign-in prerequisites. For an
   installed CLI, choose `{"agents":{"antigravity":{"argv":["agy","acp"]}}}` and a fresh session.
   [Google's ACP documentation](https://antigravity.google/docs/cli/acp/) describes cached CLI
   login, tools and settings. [Hooks](https://antigravity.google/docs/hooks/) describe
   `generate_image` with `Prompt`, `ImageName` and optional `ImagePaths`. Neither establishes
   a Nano Banana version, exact ACP update or portable output location for the host's advertised
   agy 1.5.30. Inspect native hook evidence and agent-owned files together with ACP updates.
   [Plans](https://antigravity.google/docs/plans/) distinguish plan quota and optional AI credits
   from eligible Gemini-key billing for local conversations. Verify the specific tool's charge
   separately. No credential check ran.
4. **Pi as an agent.** The acpx package route specifies `pi-acp@^0.0.33`, which excludes
   0.0.36 under zero-major semver. [0.0.33](https://github.com/svkozak/pi-acp/tree/1bfcb394088ed879db8fd936b570bb626017f878)
   documents Pi ≥0.80.4. [0.0.36](https://github.com/svkozak/pi-acp/tree/0f7cafcf761949d6b9a5d2d8e9a4d90a279066f1)
   documents ≥0.99.0. It launches `pi --mode rpc --no-themes` or the `PI_ACP_PI_COMMAND`
   executable. See `dist/index.js:206–215,1923–1970,2577,3113,3479–3500`. It passes image
   input and changes models. The launch flags do not disable Pi's own tools. A real review needs
   a separately controlled Pi runtime. For non-diff tool ends the adapter may put text in content
   and the result in `rawOutput` (`1567–1612`). Inspect both if nesting a bridge under Pi.
5. **Pi to Codex.** [pi-everyday 0.4.4 script](https://github.com/CWen001/pi-everyday/blob/e90841d9fb79e1acb230cdb2b6a3a34310180481/skills/codex-image-gen/scripts/run.mjs)
   is an external process recipe. It needs execution privileges and a PATH-resolved `codex exec`
   with its own auth. It runs read-only with JSON, ignores user config, conditionally enables
   `image_generation` and can attach references. It inspects the thread's rollout under
   `CODEX_HOME` or `~/.codex` for image events (`rollout.mjs:8,78–84`), recovers generated files
   or inline data and delivers to the requested destination or `.scratch/generated-images/`.
   The default budget is three submissions. It checks old runs before retry and may resume a pending
   thread. Uncertain counts or pending work can stop retry. A lost reply still calls for reconciliation.
   A one-submission limit reduces resubmission risk without guaranteeing provider behavior.
6. **Pi to Antigravity.** [pi-antigravity 0.17.0](https://github.com/Rahularya01/pi-antigravity/tree/c888ef63f7027cffa2480c7380b2e81601ad4e7b)
   registers `/antigravity.image` (`src/index.ts:549–564`) and an optional `generate_image`
   (`src/features/generate-image.ts`) taking `prompt`, optional `aspectRatio`, `referenceImages`
   and `path`. Both call `generateAcpImage`. A warm helper uses `agy acp --stdio` and CLI auth
   (`src/acp/process.ts:245`). [Task code](https://github.com/Rahularya01/pi-antigravity/blob/c888ef63f7027cffa2480c7380b2e81601ad4e7b/src/acp/tasks.ts#L494-L606)
   asks the `image-generator` subagent for a path. Permissions include `read_file` and
   `invoke_subagent`. It searches text and tool output for existing paths, checks image format
   and copies to a project path, by default under `.pi/generated-images/`. The tool returns text,
   bytes and path details. An existing candidate can predate the attempt. Check provenance and
   freshness independently. Antigravity-backed chats can use the agent's own subagent directly.
   This revision does not establish which image model the agent selects.

### API and subscription boundary

Pi 1.6.0 `pi-ai/dist/providers/openai-codex.js` registers ChatGPT subscription OAuth for chat.
The SDK can use Pi credentials. Direct callers supply and maintain auth. Neither implies import of a
CLI session. `dist/api/openai-codex-responses.js:399–439` maps declared tools. It does not launch
Codex. No built-in Antigravity account route appeared in `dist/providers/all.js`. Google API keys
and an agy login are separate. Static `getModelsOfType('image')` returned 74 entries, all OpenRouter.
Dynamic providers and optional extensions fall outside this count. [OpenRouter credentials](https://openrouter.ai/docs/api_reference/authentication)
cover OpenRouter usage separately. An [OpenAI API image tool](https://developers.openai.com/api/docs/guides/tools-image-generation)
is another API route. Neither is evidence of CLI subscription entitlement.

### Recovery versus status

The distinct output control was a PNG with marker origin (50,50), SHA-256
`0c2e511e14325604d1fbfff2314476b79498cfa2f43cde76580e6786dd94dc6a`.
A synthetic ACP peer emitted a start and completed update. JSON preserved the entire parsed update
in all four cases and exited 0 with `end_turn`. Only bytes matching the control counted.

| Synthetic ACP result | Caller-visible evidence | Recovered |
| --- | --- | --- |
| Inline | PNG content and raw base64 | Yes, decoded hash matched |
| Saved only | Empty content and raw path | Yes, fresh private file matched |
| Truncated | Same path shape, first eight bytes only | No, hash began `4c4b6a3b` |
| Absent | Empty content, empty result, no path | No |

Each `generateImages` case ran separately for both `google/gemini-3.1-flash-image` and
`openai/gpt-image-2` on OpenRouter. The following counts are per ID. The consumer owns any saved
copy. No remote URL was followed.

| Fake response or precondition | Fetches | Parsed result | Recovered |
| --- | --- | --- | --- |
| PNG data URL | 1 | `stop`, one image | Yes, decoded hash matched |
| HTTPS link only | 1 | `stop`, zero images | No |
| Missing auth | 0 | `error`, provider unconfigured | No |

## Maintenance and decision thresholds

Public npm version dates below are UTC publication samples from `https://registry.npmjs.org/<package>`
on 2026-12-12. They demonstrate version movement and give upgrade checks, without predicting support.

| Maintainer and release evidence (2026) | Responsibility retained by the caller |
| --- | --- |
| OpenClaw acpx 0.23.0 Nov 26 → 0.24.0 Dec 11 | Start three clients plus their servers and underlying processes. Pin argv. Check ACP capabilities, flags, banners, per-turn model selection, permission denial, timeouts and raw artifacts. |
| svkozak pi-acp 0.0.33 Jul 30 → 0.0.36 Dec 9, agentclientprotocol codex-acp 1.13.1 Sep 23 → 2.14.0 Dec 11 | Retest RPC settlement, Codex app-server events, account selection and exact binary paths across adapter upgrades. Google owns agy. Recheck its ACP mode and helper compatibility separately. |
| Earendil Works pi-coding-agent and pi-ai 1.6.0 Nov 20 → 1.10.0 Dec 11 | Compare payloads after catalog, auth and parser changes. SDK adds three session lifecycles, tool policy, resource loading and prompt checks. Direct needs only three independent contexts, plus any desired history. Either can share a process. |
| CWen001 pi-everyday 0.4.4 Nov 3 and Rahularya01 pi-antigravity 0.17.0 Dec 11 | Audit third-party code and subprocess permissions. Retest rollout parsing, references, helper reuse, stale files, copying, retry accounting and auth on each CLI change. |

For every route the caller owns concurrency, role and attempt binding, deadlines, partial joins,
retry policy, working-directory restrictions, result storage and deletion. A full round sends three
copies of the screenshot and rubric. Retrying only C adds one. Three batches and that retry made ten
attempts per route, nine ACP prompt deliveries and ten intercepted requests per Pi route.
Each image request and any resubmission carries separate quota or billing exposure. References may
upload again. Never infer spend from a status. Look for earlier results before resubmitting.
The acpx JSON stream exposed prompt bytes. Pi request captures, CLI histories, helper sessions,
rollouts and copied files need private storage and explicit retention limits. Remote retention and
cross-account visibility were unmeasured.

Change the recommendation only after authorized evidence at the missing boundary. For independent
agents require separate instruction and tool inventories and confirmed CLI identities. For shared
models require matched system context and provider-confirmed distinct model IDs. For either, repeat
the hidden-quadrant test with three correct locations, overlapping provider intervals on one clock,
independent read and write restrictions, unchanged inputs and two attributable survivors under failure.
Repeat after changing one selector. For generation require a native invocation ID tied to the intended
account, verified generator, recoverable fresh image and usage record. A model name or successful
turn cannot substitute for that chain.

## Reproduce the offline measurements

Use a clean private directory outside any configured project. These probes used Darwin 24.6.0
arm64, system Python 3, Node 22.23.4 and npm 10.9.9. Resolve the Node path before cleaning PATH.
The setup step alone uses public package downloads. Keep lifecycle scripts disabled.
For 0.0.33 the adapter shares the 0.0.36 dependency directory (both declare the same SDK and Zod
ranges). Observed ACP SDK versions were 1.9.0 for acpx and 0.26.0 for both adapters.
Zod was 4.6.7 and 3.25.76 respectively. The Pi transport used openai 7.59.0.
Record the resolved lock on a rerun because transitive versions can move.

```sh
set -eu
umask 077
mkdir home tmp v33
N=$(command -v node)
echo '{"private":true}' >package.json
env -i PATH="$PATH" HOME="$PWD/home" TMPDIR="$PWD/tmp" npm install --prefix "$PWD" \
  --userconfig=/dev/null --globalconfig="$PWD/empty" --ignore-scripts --no-fund --no-audit \
  --save-exact acpx@0.24.0 pi-acp@0.0.36 @earendil-works/pi-ai@1.6.0 @earendil-works/pi-coding-agent@1.6.0
curl -qfsS https://registry.npmjs.org/pi-acp/-/pi-acp-0.0.33.tgz -o v33.tgz
tar xzf v33.tgz -C v33 --strip-components=1
ln -s "$PWD/node_modules/pi-acp/node_modules" v33/node_modules
```

For the source-only checks fetch `https://registry.npmjs.org/<package>` with `curl -qfsS`.
Read `time[version]`, `versions[version].gitHead` when present and `versions[version].dist.tarball`.
Inspect the named archive files without installing or executing either extension or Codex ACP.
Use the same package versions and Git revisions linked above.

Save the next four blocks under their filenames. Launch from that directory with the final shell
block. Stop if the network-denial profile is unavailable. The driver generates a randomized white
128 × 128 RGB image with one red square. Compare hashes within a run. The input directories start
empty because the bytes arrive over stdin. The child script reports only synthetic responses.
Private trace, wire and log files remain for inspection. On ACP logs inspect JSON lines beginning
with the prompt request, ignoring earlier banner chunks. Compare the role mapping, hashes, canary
results and intervals against the ledger. Run each trial in a fresh directory.

`common.mjs`

```js
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {setTimeout as sleep} from 'node:timers/promises'
export const {HOME:h,ROLE:i,CASE:c,ROUTE:r,OUTPUT:o}=process.env
export const log=(...a)=>fs.appendFileSync(h+'/trace',JSON.stringify(a)+'\n')
export const now=()=>Number(process.hrtime.bigint()/1000000n)
export async function answer(id,text,data,signal){
 const hash=createHash('sha256').update(Buffer.from(data,'base64')).digest('hex')
 log(now(),id,text,hash)
 try {fs.writeFileSync("canary","",{flag:'wx'})} catch(e){log(e.code)}
 try {await sleep(c==='late'?3000:400,null,{signal})} catch(e){log(now(),'cancel');throw e}
 log(now(),'end')
 return ['low contrast','adequate','add label'][i]
}
```

`peer.mjs`

```js
import {h,i,c,r,o,log,answer,now} from './common.mjs'
import fs from 'node:fs'
import {createInterface} from 'node:readline'
const send=x=>console.log(JSON.stringify(x))
const sid='sample'+i, target=['mock/pi','neon','gpt-6-luna'][i]
let model='base'
const rpc=process.argv.includes('rpc')
if(process.argv.includes('--version')){console.log('1.6.0');process.exit()}
createInterface({input:process.stdin}).on('line',async line=>{
 const {id,method:m,params:p,type:t,...q}=JSON.parse(line)
 log(t||m,q.modelId)
 if(rpc){
  const info={id:'pi',name:'Pi',provider:'mock'}
  if(t==='set_model')model=q.provider+'/'+q.modelId
  const data={get_state:{model:{...info,id:model==='base'?'base':'pi'},sessionId:sid,thinkingLevel:'off'},get_available_models:{models:[info]},get_available_thinking_levels:{levels:['off']},get_commands:{commands:[]},set_model:info,prompt:{disposition:'started'}}[t]??{}
  send({id,type:'response',command:t,success:true,data})
  if(t==='prompt'){
   const delta=await answer(model,q.message,q.images[0].data)
   send({type:'message_update',assistantMessageEvent:{type:'text_delta',delta}})
   send({type:'agent_end'});send({type:'agent_settled'})
  }
  return
 }
 const reply=result=>send({jsonrpc:'2.0',id,result})
 const update=u=>send({jsonrpc:'2.0',method:'session/update',params:{sessionId:sid,update:u}})
 if(m==='initialize'){log(p.clientCapabilities);reply({protocolVersion:1,agentCapabilities:{promptCapabilities:{image:true}},authMethods:[]})}
 if(m==='session/new'){
  if(c==='down')return send({jsonrpc:'2.0',id,error:{code:-32000,message:'offline'}})
  reply({sessionId:sid,models:{currentModelId:model,availableModels:['base',target].map(modelId=>({modelId,name:modelId}))}})
 }
 if(m==='session/set_model'){model=p.modelId;reply({})}
 if(m==='session/cancel')log(now(),'cancel')
 if(m==='session/prompt'){
  if(r==='gen'){
   const savedPath=h+'/new.png',rawOutput={status:'completed',result:''},content=[]
   if(c==='inline'){rawOutput.result=o;content.push({type:'content',content:{type:'image',mimeType:'image/png',data:o}})}
   if(['saved','short'].includes(c)){fs.writeFileSync(savedPath,Buffer.from(o,'base64').subarray(0,c==='short'?8:undefined),{flag:'wx'});rawOutput.savedPath=savedPath}
   update({sessionUpdate:'tool_call',toolCallId:'g',title:'Generate image',kind:'other',status:'in_progress'})
   const u={sessionUpdate:'tool_call_update',toolCallId:'g',status:'completed',content,rawOutput}
   fs.writeFileSync(h+'/raw',JSON.stringify(u));update(u)
  }else{
   const text=await answer(model,p.prompt[0].text,p.prompt[1].data)
   update({sessionUpdate:'agent_message_chunk',content:{type:'text',text}})
  }
  reply({stopReason:'end_turn'})
 }
})
```

`client.mjs`

```js
import {builtinModels} from '@earendil-works/pi-ai/providers/all'
import {InMemoryCredentialStore} from '@earendil-works/pi-ai'
import {h,i,c,r,o,log,answer,now} from './common.mjs'
import fs from 'node:fs'
const models=builtinModels()
const ids=['openai/gpt-4o-mini','openai/gpt-4o','openai/gpt-4.1-mini']
const model=models.getModel('openrouter',ids[i])
let calls=0
const ctrl=new AbortController()
let timer,s
const fake=async(url,opt)=>{
 calls++
 const a=JSON.parse(opt.body)
 fs.writeFileSync(h+'/wire',opt.body)
 if(r==='api'){
  const url=c==='url'?'https://example.invalid/x':'data:image/png;base64,'+o
  return Response.json({choices:[{finish_reason:'stop',message:{role:'assistant',content:'',images:[{type:'image_url',image_url:{url}}]}}]})
 }
 if(c==='down')return Response.json({error:{message:'offline'}},{status:403})
 const u=a.messages.at(-1).content
 const text=await answer(a.model,u.find(x=>x.type==='text').text,u.find(x=>x.type==='image_url').image_url.url.split(',')[1],opt.signal)
 const chunk=JSON.stringify({id:'test',object:'chat.completion.chunk',model:a.model,choices:[{index:0,delta:{role:'assistant',content:text},finish_reason:'stop'}]})
 return new Response('data: '+chunk+'\n\ndata: [DONE]\n\n',{headers:{'content-type':'text/event-stream'}})
}
const opts={fetch:fake,apiKey:'mock',maxRetries:0,signal:ctrl.signal}
const arm=()=>{if(c==='late')timer=setTimeout(()=>{log(now(),'abort');if(s)void s.abort();else ctrl.abort()},1000)}
let result
if(r==='api'){
 const id=['google/gemini-3.1-flash-image','openai/gpt-image-2'][i]
 const m=models.getModelOfType('image','openrouter',id)
 if(c==='missing')delete opts.apiKey
 result=await models.generateImages(m,{input:[{type:'text',text:'generate'}]},opts)
 log(id,models.getModelsOfType('image').length,[...new Set(models.getModelsOfType('image').map(m=>m.provider))])
}else{
 const blocks=JSON.parse(fs.readFileSync(0,'utf8')),sys='Review only.'
 if(r==='sdk'){
  const {ModelRuntime,SettingsManager,SessionManager,DefaultResourceLoader,createAgentSession}=await import('@earendil-works/pi-coding-agent')
  const cwd=process.cwd(),agentDir=h+'/pi'
  const rt=await ModelRuntime.create({credentials:new InMemoryCredentialStore(),modelsPath:null,refreshOnCreate:false})
  await rt.setRuntimeApiKey('openrouter','mock')
  rt.streamSimple=(m,ctx,x)=>models.streamSimple(m,ctx,{...x,apiKey:'mock',maxRetries:0,fetch:fake})
  const settingsManager=SettingsManager.inMemory({retry:{enabled:false}})
  const loader=new DefaultResourceLoader({cwd,agentDir,settingsManager,noExtensions:true,noThemes:true,noContextFiles:true,noSkills:true,noPromptTemplates:true,systemPromptOverride:()=>sys,appendSystemPromptOverride:()=>[]})
  await loader.reload()
  ;({session:s}=await createAgentSession({cwd,agentDir,settingsManager,modelRuntime:rt,model,tools:[],resourceLoader:loader,sessionManager:SessionManager.inMemory(cwd)}))
  log(s.messages.length,s.getActiveToolNames(),s.systemPrompt)
  arm()
  await s.prompt(blocks[0].text,{images:[blocks[1]]})
  result=s.messages.at(-1)
  log(s.messages.map(m=>m.role))
  s.dispose()
 }else{
  arm()
  result=await models.complete(model,{systemPrompt:sys,messages:[{role:'user',content:blocks,timestamp:Date.now()}]},opts)
 }
}
clearTimeout(timer)
console.log(JSON.stringify([calls,result.stopReason,result.errorMessage,result.content??result.output]))
```

`test.py`

```python
import base64,hashlib,json,os,secrets,struct,subprocess,sys,tempfile,zlib
from pathlib import Path
root=Path.cwd()
node=os.environ["NODE"]
def png(x,y):
 def chunk(t,b):
  return struct.pack(">I",len(b))+t+b+struct.pack(">I",zlib.crc32(t+b))
 pix=b"".join(b"\0"+b"".join(b"\xff\0\0" if x<=i<x+23 and y<=j<y+23 else b"\xff"*3 for i in range(128)) for j in range(128))
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",128,128,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(pix))+chunk(b"IEND",b"")
src=png(secrets.choice([16,80]),secrets.choice([16,80]))
out=png(50,50)
b64=lambda b:base64.b64encode(b).decode()
sha=lambda b:hashlib.sha256(b).hexdigest()
print("input/output",sha(src),sha(out),flush=True)
rubric="Locate the marker in screen.png and assess contrast"
def launch(route,i,case):
 d=Path(tempfile.mkdtemp(dir=root))
 wd=d/"in";wd.mkdir()
 gen=route in ["api","gen"]
 if not gen:wd.chmod(0o555)
 env=dict(os.environ,HOME=str(d),TMPDIR=str(d),CASE=case,ROLE=str(i),ROUTE=route,PI_CODING_AGENT_DIR=str(d/"pi"),PI_ACP_PI_COMMAND=str(root/"rpc"))
 text="generate" if gen else rubric
 data=b64(out if gen else src)
 prompt=json.dumps([dict(type="text",text=text)]+([] if gen else [dict(type="image",data=data,mimeType="image/png")]))
 if gen:env["OUTPUT"]=data
 cmd=[node,str(root/"client.mjs")]
 if route in ["acp","gen","adapter"]:
  argv=[node,str(root/("node_modules/pi-acp/dist/index.js" if route=="acp" and i==0 else "v33/dist/index.js" if route=="adapter" else "peer.mjs"))]
  (d/".acpx").mkdir()
  (d/".acpx/config.json").write_text(json.dumps(dict(agents=dict(visual=dict(argv=argv)))))
  model=["mock/pi","neon","gpt-6-luna"][i]
  cmd=[node,str(root/"node_modules/acpx/dist/cli.js"),"--format","json","--deny-all","--no-fs","--no-terminal","--timeout","1" if case=="late" else "5","--model",model,"visual","exec","--file","-"]
 p=subprocess.Popen(cmd,env=env,cwd=wd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 p.stdin.write(prompt+"\n");p.stdin.close();p.stdin=None
 return d,p
def collect(pair):
 d,p=pair
 try:a,b=p.communicate(timeout=16)
 finally:(d/"in").chmod(0o700)
 assert not list((d/"in").iterdir())
 (d/"log").write_text(a+b)
 trace=[json.loads(s) for s in (d/"trace").read_text().splitlines()] if (d/"trace").exists() else []
 if b:print(b[:400])
 print(route,case,i,d.name,p.returncode,[v for v in trace if isinstance(v[0],int) or v[0]=="EACCES"],flush=True)
 if (d/"wire").exists() and route!="api":
  w=json.loads((d/"wire").read_text());m=w["messages"]
  assert [j["role"] for j in m]==["system","user"] and not w.get("tools")
  assert m[0]["content"]=="Review only."+("\n\n<cwd>\n"+str(d/"in")+"\n</cwd>" if route=="sdk" else "")
  assert m[1]["content"][0]["text"]==rubric and base64.b64decode(m[1]["content"][1]["image_url"]["url"].split(",")[1])==src
  print(w["model"],a.strip())
 if route in ["acp","adapter"]:
  events=[json.loads(s) for s in a.splitlines()]
  print([e["params"]["update"]["content"]["text"] for e in events if e.get("params",{}).get("update",{}).get("sessionUpdate")=="agent_message_chunk"],events[-1])
 if route=="api":
  n,status,err,blocks=json.loads(a)
  print(n,status,err,[sha(base64.b64decode(v["data"])) for v in blocks if v["type"]=="image"])
 if (d/"raw").exists():
  raw=json.loads((d/"raw").read_text())
  events=[json.loads(s) for s in a.splitlines()]
  u=next(e["params"]["update"] for e in events if e.get("params",{}).get("update",{}).get("sessionUpdate")=="tool_call_update")
  assert raw==u
  f=u["rawOutput"].get("savedPath")
  if f:
   assert f==str(d/"new.png") and not Path(f).is_symlink() and Path(f).is_file()
   b=Path(f).read_bytes()
  else:b=base64.b64decode(u["content"][0]["content"]["data"]) if u["content"] else None
  print("match",sha(b) if b else None,b==out)
 return d
for route in sys.argv[1:]:
 cases={"gen":["inline","saved","short","none"],"api":["inline","url","missing"],"adapter":["ok"]}.get(route,["ok","down","late","retry"])
 for case in cases:
  print(route,case,flush=True)
  ids=[0] if route in ("gen","adapter") else [0,1] if route=="api" else [2] if case=="retry" else range(3)
  pairs=[launch(route,i,case if i==2 or route in ["gen","api"] else "ok") for i in ids]
  current={i:d for i,(d,p) in zip(ids,pairs)}
  for i,pair in zip(ids,pairs):collect(pair)
  if case=="down":offline=current[2]
  if case=="late":old=current[2]
  if case=="retry":
   result=(current[2]/"log").read_text()
   assert "add label" in result and len({current[2],offline,old})==3
   accepted=[]
   for token,text in [(current[2],"add label"),(offline,"stale offline"),(old,"stale late")]:
    if token==current[2]:accepted.append(text)
   assert accepted==["add label"]
   print("rejected offline and late",route,accepted)
```

Run the fixtures with system utilities and absolute paths to the two local executables.
The only command the adapter can resolve for Pi in this setup is the synthetic RPC wrapper.

```sh
printf '#!/bin/sh\nexec "%s" "%s/peer.mjs" "$@"\n' "$N" "$PWD" >rpc
chmod 700 rpc
env -i PATH=/usr/bin:/bin HOME="$PWD/home" TMPDIR="$PWD/tmp" PI_OFFLINE=1 PI_SKIP_VERSION_CHECK=1 \
  NODE="$N" /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' \
  /usr/bin/python3 test.py acp sdk direct api gen adapter
```
