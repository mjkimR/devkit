# MCP surface checklist

Rate everything an agent reads from the repository's own MCP server by usage evidence, and find what to shrink or
sharpen. Tool names and schemas are a public interface; fewer tools is a goal only while every needed job stays
reachable.

## 1. Locate the surface

- Find every registration:
  `rg -n -g '!*.md' 'FastMCP\(|McpServer\(|@\w+\.tool\b|\w*[sS]erver\.tool\(|\.add_tool\(|registerTool\(|@\w+\.list_tools|ListToolsRequestSchema|"tools/list"'`.
- Follow each hit to the tool's name, description, input schema, output shape and annotations (`readOnlyHint`,
  `destructiveHint`, `idempotentHint`, `openWorldHint`; `ToolAnnotations` in the MCP schema).
- Rate agent-facing prompts and resources the server exposes by the same checklist.
- If the server starts without side effects, compare a live `tools/list` with what you found; conditionally or
  dynamically registered tools show only there.

## 2. Usage evidence

1. Call logs or telemetry, if the repository keeps them: call counts, error rates, parameters that vary.
2. Otherwise static references in tests, prompts, skills, agent guides and docs, excluding the definition: search a
   qualified form (the registered name in quotes or backticks, or `mcp__<server>__<tool_name>`), never a bare name
   (`search`, `get`), which matches unrelated code.
3. Remediation text: an error message, hint or another tool's description that tells an agent to call it. Such a tool
   is no removal candidate, whatever its call count.
4. With no logs and no reference outside the definition, write "no usage data".

## 3. Review questions

Tools:

- Unused: no calls, no references and no remediation text.
- Overlap: two tools whose descriptions or handlers do one job, or one always called right after another with its
  output; compare handler bodies and shared helpers called with the same arguments.
- Fragmented: several thin tools an agent must chain for one task. Flag a forced get per item just to filter
  the list. Optional detail by key after selection is no fragmentation.
- Naming: a name that does not say what the tool acts on, or related tools with no shared prefix.
- Annotations: wrong or missing, such as a mutating tool without `destructiveHint`.

Parameters:

- Always passed the same value by every call site and example, or derivable from another parameter or server state.
- Ambiguous names (`id`, `data`, `type`, `query`) where the tool takes more than one kind of thing.
- A free string that accepts only a fixed set (missing `enum`), a required parameter most calls fill with a
  placeholder, or a property whose description is missing or repeats its name.

Descriptions:

- Verbose: restates the schema, narrates implementation or carries filler.
- Indistinguishable: two descriptions an agent could not choose between; read them side by side without the names.
- Missing when-to-use: no trigger, no contrast with the nearest sibling, or no statement of what it does not do.
- Hidden constraints: limits, required order or side effects enforced in code but absent from the description.

Responses:

- Oversized: full records where an agent needs a few fields, raw dumps, internal IDs the agent cannot use; read the
  handler's return path and sample a real response when the server runs.
- Unbounded lists with no pagination, limit or truncation note telling the agent how to narrow the query.
- No concise option where responses are large and callers differ.
- For a list returning full bodies, compare the fields callers use to select an item with an existing concise
  `response_format`, filter or bulk path. If these leave unused bodies, check whether a summary and optional
  detail by key avoid fetching them without forcing a chain.
  - Keep bulk access when callers need every body. Preserve access controls, ordering, pagination and errors.
  - Cite response size separately from any claim of faster execution, which needs timing evidence.
- Errors that return stack traces or codes instead of an actionable message.
- A declared `outputSchema` that no longer matches what the handler returns.

## 4. Rating and dispositions

Rate each tool and parameter by necessity, a separate axis from priority:

- High (core, irreplaceable): keep; report only the count.
- Medium (needed but overlapping or bloated): propose merge, parameter cuts or simplification.
- Low (rarely used or replaced): a removal candidate.

- Rate no description or response finding; it is improvable, not removable. Skip it for a tool proposed for removal.
- Present a removal, rename, merge or changed default, schema or output as a contract change even with a fallback.
  Name affected clients in the repository plus known external consumers, or "unknown" for a published server.
- Propose a description or annotation change as a behavior change: it changes what agents do.
- Propose defer for a change that needs known external clients to migrate or a redesign of the tool model.
- A Low row with "no usage data" needs its own explicit confirmation by number; approving all Low rows does not cover
  it.

Present the area's findings in two tables, rows only for items that need a change, the High count in one line below:

| # | Item | Rating | Evidence | Proposal | Affected clients | Recommendation |
| --- | --- | --- | --- | --- | --- | --- |

| # | Item | Issue | Current | Proposed | Recommendation |
| --- | --- | --- | --- | --- | --- |

- Item: the tool or `tool.parameter`; `tool:description` or `tool:response` in the second table.
- Evidence: call counts, reference `file:line`s or "no usage data". Current and Proposed: the exact description
  text, or the response shape and size.
- Order rows Low first, then by impact; recommend per row.

## 5. Guards

- Never propose a mega-tool with a `mode` or `action` switch whose branches take different parameters.
- Never trade clarity for brevity: a description that drops the when-to-use or a constraint is worse.
- Never rate from the definition alone: a tool with no static reference can still have external callers.
- Check each removed tool's job against what remains.

## 6. Evidence an agreed change records

- A live `tools/list` matching the decision (names, schemas, descriptions, annotations), if the server starts
  without side effects.
- An existing test or a live call exercising each changed tool.
- The qualified-form search for every removed or renamed tool returning no hit beyond intended ones (a changelog).
- Responses still carrying what each documented caller reads.
