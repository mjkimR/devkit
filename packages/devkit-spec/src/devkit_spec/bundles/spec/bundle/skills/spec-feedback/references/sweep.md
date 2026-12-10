# Feedback Sweep

Read this for a workflow stage sweep, a Planning run's return or a user-requested session sweep.

## Entry

- **User-requested session sweep**: only an explicit user message selects it (an agent-chosen `/spec-feedback` stays
  autonomous). Cover the whole session regardless of policy; write no envelope.
- **Workflow stage**: `devkit workflow next --unit <dir>` names `collect-feedback`; zero observations passes.
  - `[SKIPPED: collect-feedback ...]`: report the stage as skipped; observed capture stays on.
  - `capture=requested-only`: record nothing and write the envelope with
    `--check "swept=PASS skipped=capture.requested-only"`; a `session` task reports the skip without one.

## Procedure

1. **Collect** unrecorded observations from this session and `git diff`.
   If a candidate is a non-actionable unverified or situational fact, record it as a volatile remark
   (`devkit docs remarks add`), not as feedback.
2. **Look up** each candidate by step 2 of the skill's recording procedure, adding `--all-namespaces` to the search:
   `devkit docs search "<symptom and asset words>" --kind feedback --history --all-namespaces -n 5`. A candidate the
   matched status says not to record is a duplicate; keep the existing ID for the report.
3. **Record** the rest by the skill's recording procedure from its step 3.
4. **Report by entry**:
   - **User request**: recorded IDs, duplicate IDs, and the open and critical counts: the `total` of
     `devkit docs list feedback -n 0` and of `devkit docs list feedback --where severity=critical -n 0`. With
     critical items, recommend a `feedback-hygiene` session; never run it unasked.
   - **Unit stage**:

     ```bash
     devkit workflow envelope new --unit <dir> --kind feedback --stage collect-feedback \
       --summary "<coverage, recorded IDs and duplicate IDs>" \
       --check "swept=PASS recorded=<n> duplicates=<n>"
     ```

     If part of the session could not be covered: `swept=FAIL <gap>` with `--unverified "<gap>"`; the stage stays
     open.
   - **`report-session` stage** (no unit): in the session report, without an envelope.

## Planning run coverage

Before every Planning return to the user, questions included, sweep this run, then write its single `worker` envelope
and last commit:

- When any of these holds, write a new `feedback` envelope at `collect-feedback` under the proposal's `envelopes/` by
  the Unit stage report above: it is the run's first return, the sweep records an observation or cannot cover part
  of the run, or the latest `feedback` envelope is not PASS.
- Otherwise, when a later enabled sweep completes with no observation, write no `feedback` envelope; add
  `--check "swept=PASS recorded=0"` to the run's `devkit workflow envelope worker` command.

An earlier PASS does not cover later work without one of these records, even when `next` passes the stage (the engine
does not check freshness); a user-requested sweep does not replace them.
