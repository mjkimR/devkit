# CLI surface checklist

Rate every command the repository's own command-line tool exposes by usage evidence, and find overlap and naming
cost. Command paths and flags are a public interface; fewer commands is a goal only while every needed job stays
reachable.

## 1. Locate the surface

- Follow each declared entry point (pyproject `[project.scripts]`, package.json `bin`, Cargo `[[bin]]`, a framework
  command registration) to its full tree, including nested groups, hidden commands and aliases.
- If the tool runs without side effects, compare with each group's `--help` output and the shell completion scripts;
  plugin or conditional commands show only there.
- Record each command by its full command path (`tool db migrate`), never by its last word.

## 2. Review questions

- Overlap: do two commands or options serve one purpose, or does a catch-all default hide one?
- Fragmented: does one goal need several commands in a fixed sequence?
- Naming: do the same concepts use different flag names or ordering across commands?
- Output volume: does a frequent command echo its inputs, repeat text or print what its files hold? Name the bytes
  each run adds.
- If a list prints bodies by default, compare bytes per run with the fields callers use to select an item.
  - Check existing concise modes and whether a stable selector and detail command or flag can fetch just the
    chosen body. Avoid requiring a call per item to select it.
  - Keep bulk exports when callers need every body. Preserve access controls, ordering, pagination and errors.
  - Check scripts reading the default. Treat a changed default, schema or output as a contract change even with a
    fallback flag. Name affected callers or unknown published use. Bytes alone prove no speedup.
- Help: does help text match behavior and lead with common usage?

## 3. Usage evidence

1. Call logs or telemetry, if the repository keeps them: call counts, error rates, flags that vary.
2. Otherwise static references in CI, task runners, hooks, scripts, tests, agent guides and docs, excluding the
   definition: search the qualified command path (`rg -n 'tool db migrate'`) and the handler symbol, never a bare word
   (`list`, `status`), which matches unrelated code.
3. With no logs and no reference outside the definition, write "no usage data".

A command with no usage can still be needed. For each removal candidate check every class and record which one keeps
a dropped candidate:

1. Remediation text: an error message or hint tells the user to run it.
2. Recovery paths: a runbook, recovery step or decision follow-up names it.
3. Guardrails: a thin-looking handler holds validation or drift checks; read its body.
4. Replacement claims: help or docs name a replacement; a claim is no evidence. If the replacement runs without side
   effects, run it; otherwise record it as `not_run` and leave it unexecuted.
5. Workflow steps: a documented workflow or release procedure needs it, however rarely it runs.
6. Shared operations and consumer settings: the operation behind it serves another caller, or consumers set its
   flags, configuration keys or environment variables.
7. Extension points: it serves plugin-registered or user-registered content.

Exclude a command from removal if the owner recorded it as kept in a prior sweep, decision or agent guide.

## 4. Rating

- High (core, irreplaceable): keep; report only the count.
- Medium (overlapping or replaceable with a migration): propose merge or deprecation with a notice.
- Low (rarely used or replaced): a removal candidate only with every evidence class clean.
- Present a removal, rename or merge as a contract change with the command path, its replacement or "none", and
  whether consumers outside the repository call it (yes, no, or unknown for a published tool).
- A Low command with "no usage data" needs its own explicit confirmation by number; approving all Low rows does not
  cover it.
- Propose defer for a change that needs known external consumers to migrate or a redesign of the command tree.

Present the removal funnel, then one table for command changes and verified output findings:

- For any retained command, give each verified output issue its own row with Rating `output`.
  Keep the command rating unchanged and the issue outside the removal funnel.
- Count High commands only, even when their output has a row.

| Stage | Count | Dropped commands |
| --- | --- | --- |

| # | Command | Rating | Evidence | Proposal | Replacement | Breaking | Recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- |

- Funnel stages: candidates, one row per evidence class that dropped any, then removable.
- Evidence: call counts, reference `file:line`s or "no usage data". Breaking: yes, no or unknown, never blank.
- Order all rows with `P1` first. Within each priority, put Low first, then by impact.
- Recommend per row and state the High count below the table.

## 5. Evidence an agreed removal records

- Each removed command path fails with a usage error (exit code 2).
- Each named replacement runs and does the removed command's job.
- The qualified-path search returns no hit beyond intended ones (a changelog entry).
- Decisions and documents that name the removed command are listed for supersession or repair.
