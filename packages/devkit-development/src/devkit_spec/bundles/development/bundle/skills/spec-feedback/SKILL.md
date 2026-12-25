---
name: spec-feedback
description: 'Records feedback on repository-owned (optionally upstream) skills, commands, rules and documents: friction, inefficiency, change requests and deliverable-changing guesses. Use when the user says "log this friction", "record feedback" or "this instruction is confusing", when an instruction blocked the task or forced a guess, for a collect-feedback or report-session stage, or for a session sweep (/spec-feedback).'
---

# spec-feedback: Repository-First Feedback Capture

One observation, one file, committed with the work. Capture writes `status: open` and never changes a status.

## When to record

| kind | Record when |
| :--- | :--- |
| `friction` | An instruction, skill, CLI command, spec document or rule blocked the task or forced a workaround |
| `suggestion` | A more efficient procedure, structure or default is visible |
| `change-request` | A specific procedure or instruction should change in a specific way |
| `question` | An instruction was ambiguous and you guessed a decision that changes a deliverable; a human should confirm. A guess that changes no deliverable is not recorded |

- Fix an ordinary task defect instead of recording it. Never record rejected non-goals or ideas without a concrete
  target.
- `FEEDBACK_POLICY` in `devkit spec policy`: `capture=requested-only` records only on the user's request;
  `coverage=repo` excludes `upstream` observations. An explicit user request overrides both.
- Choose the scope yourself, without asking: `repo` when this repository owns the asset (in-repository bundles and
  project overrides included, even if other repositories install it); `upstream` when an installed or external tool
  or bundle owns it; `unknown` when ownership is uncertain or mixed.

## Recording procedure

1. Record a `question` (at least its one-line decision) right after deciding; anything else after the current step.
2. Look up existing feedback of every status before writing:
   `devkit docs search "<symptom and asset words>" --kind feedback --history -n 5`. Read the hits; a hit is the same
   observation when it describes the same symptom of the same asset or behavior, whatever its `target` wording. No
   search score decides sameness. On a consolidated record hit (an `FB-consolidated-...` record), read only the entries that
   match the observation's words; the matching entry decides. Act on the matched status:

   | Matched status | Action |
   | :--- | :--- |
   | `open` | Record nothing; name the existing ID. Add new evidence to that file when it is inside your write scope, otherwise to the report that names the ID |
   | `dismissed` | Record nothing unless you have evidence against the recorded reason; then record and cite the ID |
   | `resolved` | Record a fresh observation; when the resolved ID still exists, cite it and set `recurring: true` |
   | `promoted`, `forwarded` | While the destination is live (an open proposal, a spec not yet `completed`, an upstream report still open), record nothing and name it. Once it is completed, rejected, closed or no longer resolves, record a new item that cites the ID |

   If no hit is the same observation, continue with step 3.
3. Write the file where the work is, `<name>` kebab-case and unused (`devkit docs resolve FB-<name>` finds nothing):
   - Proposal Planning: `docs/work/proposals/PROP-<slug>/feedback/<name>.md`.
   - Spec Unit work: `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/feedback/<name>.md` in the current spec bundle.
   - Otherwise: `specs/<YYYY-MM>/feedback/<YYYYMMDD>-<name>.md`, today's date.
4. Fill it from the [feedback template](references/template.md):
   - `target`: the asset path or command a maintainer should open.
   - `origin: user` when the user raised the point; if the user's word is the only support, record a `question`.
   - Assess the merits yourself, never "the user asked for it".
   - `severity: critical` only when the next task here will certainly block at the same point; otherwise
     `blocked` when the task could not proceed at that point, `workaround` when it proceeded by a workaround, and
     `noise` when it cost time but changed no result.
   - `recurring: true` when you have seen this before in this repository.
5. Return to the task; `devkit docs list feedback` discovers the file.

For a `collect-feedback` or `report-session` stage, a Planning run's return or an explicit user-requested session
sweep, read the [sweep procedure](references/sweep.md).

When a sweep's `feedback` envelope records no observation and is the sole pending file, commit it with
`devkit workflow envelope commit` by section 5 of the `spec` skill's `references/envelope.md`; keep a
combined manual commit when feedback files or other records accompany it.

## Completion

- `uv run devkit rules check <file>` exits `0` for each recorded file (`devkit rules fix <file>` aligns the ID and H1
  with the path).
- An observation step 2 says not to record gets one conversation line: `> Feedback exists: <ID> (<status>)`.
