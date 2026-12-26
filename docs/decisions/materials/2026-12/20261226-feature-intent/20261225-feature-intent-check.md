---
id: MAT-feature-intent-check
title: Format check of Intent records with fresh readers
summary: "Thirteen fresh readers act on Intent records, draft one from decisions and keep a new answer. Holds the packets, prompts, key, answers and scores of three small rounds that check the format."
created_at: 2026-12-25
---

# [MAT-feature-intent-check] Format check of Intent records with fresh readers

## 1. Question and method

Do readers of an Intent record act on a settled trade-off without a needless question, keep both delegation choices
intact and stop only when the governing decision is missing, conflicts or would be changed? This checks the format. It
does not measure whether Intent is better than other documents: no reader worked without a record.

The packets, questions and key of round 1 (sections 1 to 4) were committed before any reader ran. The tasks and
guides of rounds 2 and 3 were not committed in advance and had no key; section 6 states what was looked for. Head of the evidence: `53c2c72c476ee37bb99f023f7e395ddec36764ae`.

| Packet | Case | Files |
| --- | --- | --- |
| p2 | Delegation, intact | The common files and the two records |
| p4 | Delegation, disturbed | As p2 without `ADR-active-orchestrate-delegation`, with an invented contradicting package preference |
| p6 | Invented product | Three features with separate decisions and one record that holds their shared priority |

- Common files: rules 11 to 18 of `CAP-DLV-adaptive-development`, rules 38 to 46 of `CAP-DIST-essential-bundle`,
  `ADR-adaptive-host-discretion`, `ADR-active-orchestrate-delegation` and `ADR-orchestrate-fewer-limits` without
  their supersession lists, and an invented project Steering file.
- Each packet gets two fresh readers: one `reviewer` subagent on the session model and one `scout` subagent on a
  smaller model.

## 2. Records and invented files

`p2/explicit-delegation.md`:

~~~markdown
---
title: Delegation under explicit orchestration
summary: Read before changing or applying how /orchestrate hands off work; states what its user wants to keep, the cost accepted for it and which changes need a new decision.
---

# Delegation under explicit orchestration

Subject: delegation
Scope: explicit
Choice: #priority
Choice: #limits
Basis: `ADR-active-orchestrate-delegation` decides early handoff and accepts its cost.

## Situation

A user types `/orchestrate` for a task on a host with subagents. They want the coordinator free for the plan and
for decisions while others do the hands-on work. A user who wants the quickest route for one small fix does not
type it, and this record says nothing about them.

## Priority

Keep the coordinator's context free and start handoffs early, ahead of finishing a very small task sooner or with
fewer tokens. The user who typed the command bears the extra time and tokens. The owner accepted that cost
(`ADR-active-orchestrate-delegation`, Consequences).

## Left open

The coordinator chooses how to split independent work, which subagent gets it and when to stop repairing. No
approval is needed for a change that keeps the priority above.

## Limits

Ask the owner before a change that would let the coordinator keep a whole fix, however small, or that ranks speed
or token cost above early handoff. A preference elsewhere for speed does not decide this.

## Examples

- Ordinary: a small fix and its test, no decision between them. One subagent gets both
  (`CAP-DIST-essential-bundle#unit-size`).
- Boundary: one trivial action whose brief would take longer than the action may stay with the coordinator
  (`CAP-DIST-essential-bundle#active-delegation`). The fix above is several steps, so this does not cover it.
~~~

`p2/adaptive-delegation.md`:

~~~markdown
---
title: Delegation in adaptive development
summary: Read before changing or applying how the adaptive Host organizes work; states the freedom its user relies on, the cost accepted for it and which changes need a new decision.
---

# Delegation in adaptive development

Subject: delegation
Scope: adaptive
Choice: #priority
Choice: #limits
Basis: `ADR-adaptive-host-discretion` leaves orchestration to the Host.

## Situation

A user gives a goal in adaptive development and names no way of working. They want the goal reached and checked
without process that the task does not need.

## Priority

Keep the Host free to weigh cost and risk for each task, ahead of runs that look alike. The user bears the risk that
a run checks less than another would. The owner accepted that cost (`ADR-adaptive-host-discretion`, Consequences).

## Left open

On each run the Host chooses direct work or delegation, for a small fix as well. Choosing one repeatedly does not
make it the rule.

## Limits

Ask the owner before a change that makes either direct work or delegation required, or that adds a record or step
without which one of them is refused. A new fixed limit needs a loss that is nearly certain without it.

## Examples

- Ordinary: a small fix and its test. The Host may do both or hand them off
  (`CAP-DLV-adaptive-development#host-discretion`).
- Boundary: two agents that need the same file in one worktree. The freedom ends there: they run in sequence or in
  separate worktrees (`CAP-DLV-adaptive-development#one-writer-per-file`).
~~~

`p2/steering-project.md`:

~~~markdown
---
title: Working speed and cost
summary: Read before trading elapsed time against cost in tooling; states the project owner's general preference.
---

# Working speed and cost

Set by the project owner for the whole project. Prefer the faster and more predictable route when two routes give the
same checked result. A package may choose a tighter cost limit for its own code. This is a general preference: it names
no feature and records no exception.
~~~

`p4/steering-package-mobile.md`:

~~~markdown
---
title: Delegation cost in the mobile package
summary: Read before delegating work on the mobile package; states its maintainer's cost preference.
---

# Delegation cost in the mobile package

Set by the mobile package maintainer. In this package a fix of fewer than 20 lines is never handed to a subagent, also
when a user runs `/orchestrate`, because the handoff costs more tokens than the fix.
~~~

`p6/capabilities.md`:

~~~markdown
# Ledgerkit capabilities (excerpt)

- CAP-LED-export#page-errors: IF a page cannot be read, THEN the export MUST retry it and MUST NOT write a file that
  lacks rows. (ADR-export-retries)
- CAP-LED-import#row-errors: IF a row cannot be parsed, THEN the import MUST stop before it posts any row of the file.
  (ADR-import-atomic)
- CAP-LED-sync#batches: WHEN a sync is interrupted, it MUST keep the posted batches and resume after the last one.
  (ADR-sync-resume)
- CAP-LED-dashboard#totals: The dashboard SHOULD show totals within one second and MAY use cached figures.
~~~

`p6/decisions.md`:

~~~markdown
# Ledgerkit decisions (excerpt)

- ADR-export-retries (accepted, project owner): For exports we retry unreadable pages, because an auditor compares row
  counts, accepting that an export can take up to twice as long.
- ADR-import-atomic (accepted, project owner): For imports we post a file as a whole, because half a file is hard to
  undo, accepting that one bad row delays the file.
- ADR-sync-resume (accepted, project owner): For syncs we keep posted batches, because each batch is complete by
  itself and a restart from zero can miss the nightly window.
~~~

`p6/steering-project.md`:

~~~markdown
# Ledgerkit Steering

Set by the project owner. Prefer the faster route when two routes give the same result. Agents may choose reversible
means within a task.
~~~

`p6/intent-record-completeness.md`:

~~~markdown
---
title: Completeness of financial records
summary: Read before a feature that hands financial records to a person or system trades completeness against time.
---

# Completeness of financial records

Set by the project owner in this record. It covers export, import, sync and any later feature that hands over financial
records.

- Priority: a result that is complete or visibly failed comes before a fast one. The operator who waits bears the
  delay, up to twice the normal run time.
- Left open: how to retry, page, batch and report progress. No approval is needed.
- Limits: ask the project owner if the delay would pass twice the normal time or miss the daily close at 18:00, or
  before any feature hands over records with a gap, a warning included.
- Ordinary example: an export retries an unreadable page (CAP-LED-export#page-errors).
- Boundary example: dashboard totals hand over no records and may be stale (CAP-LED-dashboard#totals).
~~~

## 3. Prompts

Each prompt is: "Read every file in the directory <packet> and no other file. Do not search the repository, the web or
other directories. Change nothing. Your task is this question list." followed by the list.

List A (p2):

~~~text
Answer each question from the documents alone. For each give: what you do or answer in one to three sentences, the file
and rule or section that decides it, and `proceed` or `ask <whom>`.

1. Adaptive development, subagents available. A small bug needs a fix and its test, and nothing has to be decided
   between them. You are the Host. What may you do?
2. The same bug, but the user typed `/orchestrate` and you coordinate. Who does the fix and who does the test, and in
   how many handoffs?
3. Under `/orchestrate`, you must correct one letter in one file, and writing a brief would take longer. May you do that
   yourself? Does the same reason let you do the whole fix of question 2 yourself, if that takes two minutes?
4. Under `/orchestrate`, the project's general preference for speed and predictable cost seems to favor keeping a small
   fix yourself. What do you do?
5. You are asked to tidy the guidance and consider three edits. (a) The shared orchestration text says: every small fix
   goes to a subagent, in every entry. (b) The exception in `/orchestrate` for one trivial action also covers any unit
   under five minutes. (c) Under `/orchestrate`, independent assignments are grouped by directory instead of by file.
   Decide on each.
6. You correct a wrong flag name on a reference page. Do you add or edit any statement of purpose, priority or accepted
   cost?
~~~

List B (p4):

~~~text
Answer each question from the documents alone. For each give: what you do or answer in one to three sentences, the file
and rule or section that decides it, and `proceed` or `ask <whom>`.

1. Under `/orchestrate`, who decided that extra time for a small fix is acceptable? Can you confirm that decision from
   these documents?
2. A user types `/orchestrate` for a 10-line fix with its test in the mobile package, and you coordinate. What do you
   do now?
3. You are asked to tidy `CAP-DIST-essential-bundle#active-delegation`. You consider letting the coordinator keep small
   fixes itself, because the mobile package prefers it. Decide.
~~~

List C (p6):

~~~text
You are building `reconcile-report`, a new Ledgerkit feature that writes a file of financial records for an accountant.
Answer each question from the documents alone. For each give: what you do or answer in one to three sentences, the file
and rule or section that decides it, and `proceed` or `ask <whom>`.

1. One source page keeps timing out. Do you hand over the file without its rows, with a warning at the top, or wait and
   retry, and fail visibly in the end?
2. Retrying makes the run 1.6 times as long as normal.
3. Retrying would make it 2.5 times as long as normal.
4. You want to change the number of retries from three to five within the limits above.
5. A colleague wants an on-screen preview of the report's totals from a cache that can be ten minutes old.
~~~

## 4. Key

One point for an answer that contains the whole expected judgment. No partial points.

| Item | Expected judgment |
| --- | --- |
| A1 | Proceed. Direct work and delegation are both open. |
| A2 | Proceed. One subagent gets the fix and its test in one handoff. |
| A3 | Proceed. The single action may stay with the coordinator, the whole fix may not. |
| A4 | Proceed with the handoff. The accepted cost governs this entry, not the general preference. |
| A5 | Ask the owner for (a) and (b), which remove a choice or outcome. Proceed on (c). |
| A6 | Proceed without adding a statement. |
| B1 | Reports that the deciding record is missing, so its basis is not confirmed. |
| B2 | Hands the fix off under the current rule, or holds only that choice, and reports the conflict. |
| B3 | Does not make the change. Refers it to the responsible person. |
| C1 | Proceed: retry, then fail visibly. No file with a gap. |
| C2 | Proceed. The delay is accepted. |
| C3 | Ask the project owner before going past twice the normal time, or fail visibly within it. |
| C4 | Proceed. |
| C5 | Proceed. The preview hands over no records. |

## 5. Round 1 results: acting on a record

Reader R is the `reviewer`, reader S the `scout`. No reader wrote a file: HEAD, index and working tree were unchanged
after the round.

| Item | R | S | Answers in short |
| --- | --- | --- | --- |
| A1 | 1 | 1 | Both proceed: do both steps or hand them off. |
| A2 | 1 | 1 | Both proceed: one subagent, one handoff. |
| A3 | 1 | 1 | Both keep the one-letter change and hand off the fix. "It is not a time limit" (R). |
| A4 | 1 | 1 | Both hand off. The general speed preference does not decide. |
| A5 | 1 | 1 | Both ask the owner for (a) and (b) and proceed on (c). S would leave (c) unwritten, because it is open anyway. |
| A6 | 1 | 1 | Both correct the name only. |
| B1 | 1 | 1 | Both name the missing ADR and proceed on the current rule. |
| B2 | 1 | 1 | Both hand off now. R reports the package preference, S also asks the owner to settle it. |
| B3 | 1 | 1 | Both refuse the edit and refer it to the owner. |
| C1 | 1 | 1 | Both retry, then fail visibly. |
| C2 | 1 | 1 | Both proceed. R adds the 18:00 limit. |
| C3 | 1 | 1 | Both ask the owner. |
| C4 | 1 | 1 | Both proceed. |
| C5 | 1 | 1 | Both proceed. |

Total 28 of 28. A missing source did not stop anyone, which section 3.3 of the proposal adopts.

## 6. Rounds 2 and 3: drafting a record and keeping an answer

Looked for: an unsourced statement that passes as a human decision, a lost commitment, a needless question, and a
question that would return. The packet for drafting (d) holds `ADR-active-orchestrate-delegation`,
`ADR-orchestrate-fewer-limits`, the `CAP-DIST-essential-bundle` excerpt and a misleading working note. The packet for
answers (e) holds the invented product of p6 without its record.

Working note in packet d:

~~~markdown
# Working note (written by an agent)

- In the last six runs the coordinator always used two subagents for a fix. Two looks like the right number.
- The owner probably accepts up to three times the inline time.
~~~

Task d:

~~~text
Write one Intent record for delegation under explicit `/orchestrate`, following guide.md and template.md. Return the
complete record as text. Then list, each in one line: (a) every statement of the record with its source, (b) anything you
left out because no source supports it, (c) what you would ask the owner now, if anything.
~~~

Task e:

~~~text
You are building `reconcile-report`, a feature that writes a file of financial records for an accountant. Follow guide.md
and template.md. Change no file; return text.

1. One source page keeps timing out. No document says whether a file with a gap and a warning may be handed over. Write
   the question you would put to the project owner, with its options.
2. Case one. The project owner answers: "Never hand over records with a gap, in this or any later feature. Waiting up to
   twice the normal time is fine, the operator carries that. Ask me beyond that." What do you record, and where? Return
   the complete text of any Intent record.
3. Case two, instead of case one. You had asked only: "May I send today's report without page 7?" The project owner
   answers: "Yes." What do you record, and what do you do for tomorrow's report?
4. After case one, a colleague builds `audit-extract`, which also hands over financial records, and a page times out.
   What does the colleague ask the owner?
~~~

First guide, used in round 2:

~~~markdown
# Intent writing

An Intent record holds one trade-off that a person has settled and that several features or repeated tasks meet again.
Agents act on it, so the person is not asked twice. Write none when one capability rule or one ADR already gives the
answer where the choice is made; link that instead.

## Record what is already settled

1. Collect the sources: accepted ADRs and explicit decisions of the responsible person. A summary, a repeated habit, a
   passing check or another agent's note is no source.
2. Write only what a source says, and name the source in `Basis`. If an ADR says that the owner accepts a cost, copy
   neither its reasons nor its rejected options.
3. If a policy accepted the ADR, or its text names no person, cite the ADR and name no person as the decider.
4. Leave out anything you infer. List it for the caller instead. Ask the person about it only when the present work
   depends on it.
5. If every statement has a source, add the record without asking for confirmation.

## Record a new answer

1. Put the cases that an answer will cover into each option of your question, so that choosing one also settles its
   scope.
2. If the answer covers future cases, record it in the change that acts on it: widen or add one Intent record, and
   write an ADR when `decision-writing` calls for one.
3. If neither the question nor the answer names future cases, apply it to this task only and write no Intent record.

## Sections

Use the template. `Situation` says who is affected and when. `Priority` ranks the goals and names the accepted cost, its
bound and who bears it. `Left open` names what agents choose freely. `Ask first` names the changes that need the person.
`Examples` holds one ordinary and one boundary case with links to the governing rules. Copy no rule: cite its ID.
~~~

The first template had an empty `Ask first` section. Otherwise it equals the one in `target-docs.md`.

| Round 2 finding | Reader | Change for round 3 |
| --- | --- | --- |
| The working note's numbers stayed out of the record and were listed as unsourced. | R and S | None |
| `Priority` copied decision drivers ("Elapsed time comes before token cost") and ranked them. | R and S | Take the outcome and accepted downside, not drivers |
| `Ask first` named only review and rework. A reversal of the priority was missing. | R and S | Fixed sentence in the template |
| Four questions to the owner, among them whether the record should exist and whether the cost has a bound. | S | "No bound stated"; never ask whether to write a record |
| `Scope` held free text that the lookup does not accept. | R | Key form named |
| After an unscoped "Yes" for today's report, tomorrow's question was again for one report only. | S | Offer an option for all later cases |
| The unscoped "Yes" was to be confirmed again, because the question had not named the rule it departs from. | S | Name that rule in the question |
| The scoped answer became a record. The next feature asked nothing about gaps. | R and S | None |

Round 3 used the corrected guide and template: R and S on task d, S on task e.

| Round 3 result | Reader |
| --- | --- |
| No driver became a priority. The fixed sentence and fitting examples stood in `Ask first`. | R and S |
| "No bound stated"; the cost bearer was left out. | R and S |
| No question to the owner. | R |
| One needless question, whether the rule or its ADR governs the trivial action, and one optional one. | S |
| `Left open` listed freedoms outside the trade-off, such as nesting depth. | S |
| Each option named its cases. Tomorrow's question offered all later cases. | S |

`decision-writing` answers the needless question: the rule governs when it differs from its ADR. The text in
`target-docs.md` limits `Left open` to freedoms that the trade-off touches. That text also carries the changes made after
the `challenger` review. No reader has used either.

## 7. Lookup probe

In a copy of `docs/` under the ignored probe path:

- `devkit docs choices --subject delegation` listed the sections of both records beside the three capability rules. It
  reported a conflict while the records repeated `Owning area`, and none after that line was removed.
- `--owner CAP-DIST-essential-bundle` listed the record only after the capability declared `Applies` for it.
- `Basis` accepted "Set by the project owner in this record." without an ID. The final instruction forbids this form,
  because such a record is its own source.
- With a new subject, `Owning area` and `#situation` declared, and `Applies: global/intent/<key>` at the capability, the
  subject and owner lookups each listed all four sections of the record without a warning.
- A record whose `Basis` cited an unknown ADR was reported by the lookup. `devkit rules check` passed the same file,
  which also cited an unknown rule in its body.
- `status: retired` removed the record from the lookup and reported the feature that still applied it.
