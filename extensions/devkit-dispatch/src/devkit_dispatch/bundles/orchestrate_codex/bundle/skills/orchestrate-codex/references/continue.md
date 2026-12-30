# Continue a dispatch

Read this before a follow-up request, a sandbox change or a failed, timed-out or refused-lock run.

## Follow-ups

- For a follow-up, refinement, fix or next phase of the same task in the same workspace, resume the recorded session
  so the run keeps its context; it keeps `$kit-orchestrate` without another invocation.
- Start a fresh run only for an unrelated task, a different workspace or a finished milestone whose context would add
  noise.
- Keep the recorded model slug, effort and sandbox unless the user or the task phase changes them. If the user asks
  for another model, record the new slug the output reports and pass it on later resumes.
- Give every resume the same writable roots as a launch: the Git common directory, the uv cache directory and every
  path the user granted in this dispatch.

## From read-only to workspace-write

When the user approves moving a read-only investigation or plan to implementation, resume the same session with
`--sandbox workspace-write` and the writable roots, and give the agreed scope, the acceptance criteria and the brief
clauses of the main skill in the resume prompt.

## Failures

- If the output reports `CODEX_WRITER_ACTIVE`, a timeout or no final message, run `<devkit> codex status` before
  anything else and wait for a live run on the workspace to exit; never launch a duplicate.
- If the output reports a missing Codex executable, an authentication or quota failure, report it to the user and
  stop; do not retry unchanged.
- If a resume fails for another reason, present the error events to the user and resume only with the user's
  decision.
