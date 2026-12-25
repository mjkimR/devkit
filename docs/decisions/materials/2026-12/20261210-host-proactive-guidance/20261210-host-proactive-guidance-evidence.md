# Planning turn 1 evidence (HEAD d628014c4)

Recorded from historical Git `086c6f856b5512ead64c1ec40c0c007fcf9a8cde:docs/proposals/PROP-host-proactive-guidance/envelopes/scout-01.yaml` and historical Git `086c6f856b5512ead64c1ec40c0c007fcf9a8cde:docs/proposals/PROP-host-proactive-guidance/envelopes/scout-02.yaml`. `B` = `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle`.

## 1. Accept, land and handoff restatements (item d)

| # | Passage | Lines | Words | Facts unique to it |
| --- | --- | --- | --- | --- |
| P1 | `B/skills/spec-orchestrate/SKILL.md` loop step 4 | 23 | 79 | sync and check the landed head in fresh processes; no git-operator job before or after acceptance |
| P2 | `B/skills/spec-review-proposal/SKILL.md` step 4 | 16 | 137 | preparation refusal writes nothing; `needs_recovery` with `completed_steps`; never rerun a deterministic refusal |
| P3 | `B/skills/spec-review-proposal/SKILL.md` closing paragraph | 24 | 51 | handoff waits for the landed final checks (`spec-integrate` steps 6-9) |
| P4 | `B/skills/spec/references/worktree.md.jinja` section 1 | 12-20 | 210 | under `auto` handoff reads `proposal-handoff` from base with declared `dev_effort`; `SPEC_HANDOFF_COMMIT_REFUSED` recovery; post-handoff link check |
| P5 | `B/skills/spec-next/references/workflow-signals.md` Human gates | 8-18 | 98 | decline command |
| P6 | `B/workflows/sdd-proposal.md` gate rules | 107-113 | 382 | acceptance request contents; no `--note` |
| P7 | `B/workflows/sdd-proposal.md` Handoff stage bullet | 105 | 44 | "Merge the Planning branch ... then run handoff" (stale: the merge is an `accept-plan` effect, `CAP-DLV-delivery-workflows` rule 5, `CAP-DLV-proposal-acceptance` section 4.5) |

Total 1,001 words; the draft's 828 does not reproduce at this HEAD. Shorter restatements: `B/skills/spec-next/SKILL.md:35`,
`B/skills/spec-next/references/post-handoff.md:3-5`, `B/skills/spec-orchestrate/references/git-operator-operations.md:9,15`,
`B/AGENTS.md.jinja:55-56`, `B/skills/spec/references/proposals-catalog.md:10-11`, `B/templates/proposal.md:46`,
`B/skills/spec/references/completion.md:19`.

Normative owner: `CAP-DLV-proposal-acceptance` section 4.5 (lines 116-163). `sdd-proposal.md` gate rules are workflow-definition
text, authoritative under `CAP-DLV-delivery-workflows` rule 2, so they keep the gate facts and shed procedure.

## 2. Direct-mode records (Q1)

- Guidance: `B/skills/spec/references/worker-records.md:9` (direct Host writes the `worker` envelope when it stops for the user or
  ends the activity; a pause without question or problem records `completed`), `:16` (`--effort` is the only effort record), `:50`
  (direct Host writes the `answer` envelope), `:65` (direction answering no recorded question needs no `answer`).
- Engine: no gate requires a `worker` envelope (`packages/devkit/src/devkit_agt/features/workflow/services/evaluation/primitives.py:96-105`);
  holds read only existing envelopes (`models/envelope.py:357-387`); `--answers-to` needs a `worker` envelope with questions
  (`services/envelope/authoring.py` `_reference_error`); `accept --direct` repair refuses only when a `worker` envelope exists
  (`packages/devkit-spec/src/devkit_spec/features/proposals/usecases/accept.py:184-185`).
- What a full exemption loses: the `plan-accept` hold and the requests view for open questions (and their survival over
  context loss), the answer record, the effort record named by `CAP-DLV-delivery-workflows` (line 222) and the plan-accept request,
  the feedback-sweep anchor (`B/skills/spec-feedback/references/sweep.md:40-43`), and the hold of a direct-mode problem.
- Inconsistency: `CAP-DLV-workflow-envelopes` section 1.1 (line 76) says "a run of delegated work", while the `worker` row of
  `CAP-DLV-delivery-workflows` section 4.5 (line 492) names the direct Host.
- Decision record: `ADR-orchestration-workers` (alias `ADR-run-records-and-activity-branches`), "Run records and the hold":
  every run ends with one `worker` envelope, no direct-mode carve-out.

## 3. Planning by the Host in orchestrated mode (Q2)

- Mode is chosen per activity (`B/skills/spec-orchestrate/SKILL.md:8`; `ARCH-04-delivery-strategy` shows Proposal Planning as
  `direct` or `orchestrated`). No rule forbids the Host from running one unit's Planning while it orchestrates others.
- Runner wording: `B/skills/spec/references/planning.md:3`, `CAP-DLV-proposal-planning` rule 28 (line 300), `CAP-DLV-delivery-roles`
  rule 3 and line 136. "retain inline Planning" (`B/skills/spec-orchestrate/SKILL.md:15`, the draft's ":14") is the
  session/spec intent agreement (`B/skills/spec/references/classification.md:17-22`).

## 4. Host-answered questions (Q3)

- `by: host` = "the Host's own decision within approved scope" (`worker-records.md:59`); only the user answers `Direction tradeoff:`
  (`worker-records.md:60`, `CAP-DLV-proposal-planning` rule 32). Engine validates the value only.
- Every passage routes worker questions to the user: `worker-records.md:49`, `planning.md:45`,
  `B/skills/spec-delegate/references/worker.md:70`, `CAP-DLV-delivery-roles` section 4.1.2 (line 285).
- "Agreed scope" criterion: `B/skills/spec/references/classification.md:21`, `worker-records.md:25`.

## 5. Question context and title limit (e, f)

- `context`: "for a reader who has not seen the work" (`worker-records.md:24`) versus "what it rests on"
  (`CAP-DLV-human-interaction` line 62). Read only by the request view (`requests.py:72,162`, `cli/render.py:130`).
- `TITLE_LIMIT = 40` (`packages/devkit/src/devkit_agt/features/workflow/models/requests.py:17`): truncates engine titles (`:96,109`),
  rejects longer question titles (`services/envelope/model.py:252-253`), test `tests/integration/features/workflow/test_envelope_hold.py:101`.
  No UI renderer in the repository consumes requests; no document marks the request JSON as a published external contract.
