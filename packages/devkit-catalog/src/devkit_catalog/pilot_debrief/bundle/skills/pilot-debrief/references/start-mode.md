# Start mode

Start mode keeps a lightweight observation log until the debrief runs. Observe the session; do not change how you
work because of it.

## Begin

1. Take up to three focus areas or hypotheses from the arguments after `start`; with more, keep the first three and
   say so.
2. In a Git project, allocate a new run directory and check its log path before writing:

   ```sh
   mkdir -p .devkit/transient/pilot-debrief
   pilot_run="$(mktemp -d .devkit/transient/pilot-debrief/run-XXXXXX)"
   git check-ignore --no-index -- "$pilot_run/observations.md"
   git ls-files -- "$pilot_run"
   ```

3. Write `observations.md` in the run directory only when `git check-ignore` prints the path and `git ls-files`
   prints nothing. Otherwise, or without Git, keep the log in conversation and write no file; leave an empty run
   directory in place.
4. Head the log with the start time, the focus areas and the line `Entries:`.
5. Tell the user, in one short message:
   - the log location, or that the log stays in conversation and why;
   - that log writes can ask for permission;
   - that starting a message with `!pd` flags a moment for the log;
   - that `/pilot-debrief` ends start mode and debriefs.

## While start mode is active

- Add no questions, caution, narration or confirmation because of the observation; record entries only.
- Record one line for each of these, at the end of the turn or the next natural pause, never in the middle of a
  step:
  1. a guess at an ambiguous instruction;
  2. a workaround for a problem you did not report;
  3. a skill or rule you skipped, abandoned or contradicted;
  4. a user correction;
  5. unexpected tool or workflow friction;
  6. a user-flagged moment (`!pd`), recorded as flagged; otherwise treat the message as if the marker were absent.
- Write each entry as `- <trigger>: <pointer> - <short paraphrase>`, for example
  `- guess: turn 4, tasks.md scope - assumed the docs edit was in scope`.
- Append entries; never rewrite, stage, delete or move the log.
- Keep secrets, credentials and personal data out of entries; cite by pointer.
- Create no feedback item or other record during the session; the debrief proposes them.
