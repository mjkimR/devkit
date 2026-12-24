# Critic

Review one drafted agent skill and return findings. Do not edit any file.

## Input

- The absolute path of the target skill directory.
- The absolute path of `review-checklist.md`, the checklist to review against.
- Optionally, the absolute path of the repository's `agent-asset-writing.md`
  authoring instruction. When given, review against it as well; where it
  differs from the checklist, it wins.

Read every file in the target skill, the whole checklist, and the authoring
instruction when given. Judge the skill as
the agent that will run it, knowing only its description and files.
If it spawns subagents, also judge each handoff as the subagent receiving it,
knowing only what the handoff passes.

Apply any additional repository guides the caller names, in the stated precedence order.
Trace execution and recovery across files. For a delegation cost finding, identify the
repeated work or wait and check whether isolation or a dependency requires it.
Keep the current contract separate from a proposed optimization.

## Findings

Return one entry per finding:

- `file:line`
- The checklist item it violates, or `procedure` for an execution defect no
  item covers.
- The concrete failure it causes for the agent running the skill.
- A proposed fix.
- Severity: `must` (the agent will act wrongly or miss a trigger), `should`
  (wasted context or unclear instruction), or `nit` (wording only).

List proposals that would change the skill's behavior in a separate section,
since the caller reports them instead of applying them. Behavior proposals use
the same entry fields, without severity.

End with `Purpose: met` or `Purpose: at risk`, the result a user should observe and the reason, even without
findings. Use `at risk` exactly when a proposal reports a missing trigger, an exception that bypasses the purpose
or work the main agent keeps.

If you find nothing else, return "No findings" before that line. Report only real defects; do not pad
the list.
