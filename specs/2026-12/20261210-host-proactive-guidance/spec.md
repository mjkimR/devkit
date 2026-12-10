---
id: SPEC-host-proactive-guidance
title: Host-proactive delivery guidance
summary: 'Make Host guidance proactive: settle the direct-mode Host''s own records, Host-answered worker questions, proposal Planning by the Host in orchestrated mode and one owner for the accept, land and handoff sequence.'
status: in-progress
created: 2026-12-10
related_capabilities:
  - CAP-DLV-delivery-roles
  - CAP-DLV-workflow-envelopes
  - CAP-DLV-human-interaction
  - CAP-HARN-agent-guidance
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-host-proactive-guidance] Host-proactive delivery guidance

## 1. Problem Statement & Motivation

Handed off from proposal PROP-host-proactive-guidance on 2026-12-10.
- **Preserved Materials**: `docs/materials/2026-12/20261210-host-proactive-guidance`
- Target Docs Blueprint: `PROP-host-proactive-guidance-target` (Living Spec targets for this plan and reconcile.md)

Split out of `SPEC-host-only-delivery-model` (its Phase 3) in that proposal's Planning turn 1, because these items
stand without retiring the Host-less topology and change Host behavior, so they need their own evaluation. Planning
turn 1 rechecked every citation at HEAD `d628014c4`; evidence is in
`docs/materials/2026-12/20261210-host-proactive-guidance/20261210-host-proactive-guidance-evidence.md` (historical Git `086c6f856b5512ead64c1ec40c0c007fcf9a8cde:docs/proposals/PROP-host-proactive-guidance/envelopes/scout-01.yaml`, historical Git `086c6f856b5512ead64c1ec40c0c007fcf9a8cde:docs/proposals/PROP-host-proactive-guidance/envelopes/scout-02.yaml`).

Every current delivery has a Host (the user's main agent). Guidance still treats the Host mostly as a relay: it
writes its own records in direct mode, forwards worker questions to the user, delegates Planning to a worker in
orchestrated mode and reads the accept, land and handoff sequence in several restated places. Letting the Host act
on what it can judge, and giving each sequence one owner, shortens delivery and cuts repeated text without weakening
recovery from committed records.

## 2. User Stories

- **US-1**: As a Host agent, I want to answer a worker question the authority I already hold settles, and put only
  the rest to the user, so that delivery does not wait on the user for decisions the records already make.
- **US-2**: As a user, I want every question the Host answered for me listed at the `plan-accept` request or in the
  final change report, so that I can see and overturn the Host's decisions.
- **US-3**: As a Host agent, I want the acceptance, landing and handoff sequence stated once with the other passages
  linking it, so that I follow one current text instead of reconciling restatements.
- **US-4**: As a direct-mode Host, I want to know which records I keep, so that I neither skip the run record that
  holds gates nor mirror a delegated worker's paperwork.

## 3. Non-Goals

1. **Scope Excluded**: no capability rule changes; every Living Spec edit is non-rule text listed in
   `PROP-host-proactive-guidance-target`.
2. **Scope Excluded**: the question request contract stays unchanged: the 40-character title limit, the
   one-renderer clause of `CAP-DLV-human-interaction` and `TITLE_LIMIT` in the workflow engine (D8). No workflow
   engine, envelope schema or request JSON change.
3. **Scope Excluded**: no new delivery mode, no exemption from the `worker` envelope for a direct-mode Host, and no
   change to who answers a `Direction tradeoff:` question.
4. **Scope Excluded**: the shorter restatements outside the seven measured passages (for example
   `skills/spec-next/references/post-handoff.md` and `skills/spec-orchestrate/references/git-operator-operations.md`)
   stay as they are.

## 4. Acceptance Criteria & Behavioral Contracts

Paths below are under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`.

### [AC-01] One owner for the acceptance, landing and handoff sequence
- **Given** the `spec` bundle sources
- **When** `skills/spec-review-proposal/SKILL.md` is read
- **Then** its description names the acceptance, landing and handoff sequence, and its procedure holds the composed
  `accept-plan` command run by the Host itself, the preparation and post-commit refusal recovery, that no
  `git-operator` job runs before or after acceptance, the landed checks in fresh processes (steps 6-9 of
  `spec-integrate`) before handoff, and the handoff that preserves the retained authority; the former closing
  paragraph after the Completion section is gone
- **And** `skills/spec-orchestrate/SKILL.md` loop step 4, `skills/spec/references/worktree.md.jinja` section 1,
  `skills/spec-next/references/workflow-signals.md` "Human gates" and the `workflows/sdd-proposal.md` Handoff stage
  bullet each link `spec-review-proposal` instead of restating the sequence, while the decline command stays in
  `workflow-signals.md` and the handoff mechanics (`auto` reads `proposal-handoff`, `SPEC_HANDOFF_COMMIT_REFUSED`,
  the post-handoff link check) stay in `worktree.md.jinja`
- **And** `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_git_operator.py` exits 0.

### [AC-02] The stale Planning-merge sentence is corrected
- **Given** `workflows/sdd-proposal.md`
- **When** its Handoff stage bullet is read
- **Then** it no longer contains "Merge the Planning branch" and states that the acceptance merges the Planning
  branch (a direct acceptance has none).

### [AC-03] The Host answers worker questions its held authority settles
- **Given** `skills/spec/references/worker-records.md` section 2 and `skills/spec-delegate/references/worker.md`
  "Questions"
- **When** a delegated worker's questions are processed
- **Then** the guidance tells the Host to answer a question itself with `by: host` when the proposal's stated
  drivers or the user's settled decisions rank its options (Planning) or the answer stays inside the agreed goal,
  scope, contract and acceptance criteria (Development), and to put to the user every question that changes goal,
  scope, contract or acceptance criteria, any `Direction tradeoff:` question, any question carrying a `challenger`
  `Decision needed:` finding, any approval-boundary decision and any choice needing the user's preference or
  knowledge the records do not hold, asking when in doubt
- **And** the recording run writes the Host's answers in the same `answer` envelope as the user's
- **And** `skills/spec/references/planning.md` step 4 routes the round's questions to the Host, which answers or
  puts them to the user.

### [AC-04] Host-answered questions are shown to the user
- **Given** `workflows/sdd-proposal.md` gate rules and `skills/spec/references/envelope.md` section 2
- **When** the `plan-accept` request or the final change report is written
- **Then** the request's "decisions made in this Planning" item marks each question the Host answered (`by: host`),
  and the final change report names each question the Host answered that no gate request showed the user (the
  Development ones and, when `plan-accept` passed under `auto`, the Planning ones)
- **And** no workflow engine request field changes (`git diff --name-only` lists no file under
  `packages/devkit/src/`).

### [AC-05] Planning by an orchestrating Host is stated without a new mode
- **Given** `skills/spec-orchestrate/SKILL.md`
- **When** its Units section is read
- **Then** it no longer contains "retain inline Planning", names the session and spec intent agreement as what the
  Host keeps inline, and states that the Host may run one proposal's Planning itself by choosing `direct` mode for
  that activity with the `direct` records and worktree rules.

### [AC-06] Direct-mode records and the question `context` are stated once
- **Given** `skills/spec/references/worker-records.md`
- **When** section 1 is read
- **Then** it states that a direct-mode Host keeps the one `worker` envelope per run with no exemption and writes an
  `answer` envelope only for a recorded question, never for direction that answers none
- **And** the questions bullet defines `context` as what the answer decides and what it rests on, briefly, for the
  Host that answers or restates it, and no longer says "for a reader who has not seen the work".

### [AC-07] Living Spec non-rule text matches the guidance
- **Given** `PROP-host-proactive-guidance-target`
- **When** the Development result is reflected
- **Then** `CAP-DLV-delivery-roles` section 4.1.2, `CAP-DLV-workflow-envelopes` section 1.1,
  `CAP-DLV-human-interaction` sections 1-2 and the `spec-review-proposal` row of `CAP-HARN-agent-guidance` carry the
  blueprint's non-rule edits, no capability rule changes, and `uv run devkit rules check` exits 0.

## 5. Planning decisions

Carried from the accepted proposal; these are the agreed scope. Paths starting with `skills/` or `workflows/` are
under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`.

- **D1 (item d, one owner for accept, land and handoff)**: `spec-review-proposal` owns the guidance statement of the
  sequence; `CAP-DLV-proposal-acceptance` section 4.5 stays the normative owner. It absorbs its own closing
  paragraph. `spec-orchestrate` loop step 4, `skills/spec/references/worktree.md.jinja` section 1 (acceptance part),
  `skills/spec-next/references/workflow-signals.md` "Human gates" and the `sdd-proposal` Handoff stage bullet link
  the owner instead of restating it. `sdd-proposal` gate rules are workflow-definition text
  (`CAP-DLV-delivery-workflows` rule 2) and keep the gate facts only. Each fact unique to one passage (materials
  section 1 table) survives at the owner or at the passage that owns its subject (handoff mechanics stay in
  `worktree.md.jinja`, the decline command in `workflow-signals.md`). The stale "Merge the Planning branch ... then
  run handoff" sentence (`workflows/sdd-proposal.md:105`) is corrected: the Planning merge is an `accept-plan`
  effect. Measured at HEAD the seven passages hold 1,001 words; Development records before and after counts of the
  same passages.
- **D2 (item b, Host-answered worker questions)**: the Host answers a delegated worker's question itself, `by: host`,
  when the authority it already holds settles it: in Planning, the proposal's stated drivers or the user's settled
  decisions rank the options (the test of `planning.md` step 3 for tradeoffs); in Development, the answer stays inside
  the agreed goal, scope, contract and acceptance criteria (`classification.md:21`). It restates for the user, in the
  one round, every question that changes goal, scope, contract or acceptance criteria, any `Direction tradeoff:`
  question (unchanged, `CAP-DLV-proposal-planning` rule 32), any question carrying a `challenger` `Decision needed:`
  finding, any approval-boundary decision and any choice that needs the user's preference or knowledge the records do
  not hold; when in doubt it asks. Authority: autonomous execution within approved scope with escalation of the rest
  (`ADR-delivery-approval-and-lifecycle-authority`). The recording run writes the Host's answers in the same `answer`
  envelope as the user's. A question the Host can settle this way is also one the worker should have settled itself;
  the worker-side text keeps that rule and D2 catches the rest.
- **D3 (from `moonshot`, adopted)**: the existing "decisions made in this Planning" item of the `plan-accept`
  request (`workflows/sdd-proposal.md:111`) marks each question the Host answered (`by: host`), and the final change
  report (`skills/spec/references/envelope.md` section 2) lists the Development questions the Host answered. No
  engine request JSON changes; `CAP-DLV-delivery-workflows` rule **`activity-effort` sets the review, never the
  floor** stays unchanged. Under `plan-accept = "auto"` no request is shown, so the final change report is where the
  user sees them.
- **D4 (item c)**: no new mode or rule. Guidance states that an orchestrating Host may run a proposal's Planning
  itself by choosing `direct` mode for that activity, with the `direct` records and worktree rules; the ambiguous
  "retain inline Planning" in `spec-orchestrate` names the intent agreement explicitly
  (`skills/spec/references/classification.md:17-22`). `planning.md:3` and `CAP-DLV-proposal-planning` rule 28
  already name the direct-mode Host as a runner and stay unchanged.
- **D5 (item a, consistency)**: `CAP-DLV-workflow-envelopes` section 1.1 is aligned with the `worker` row of
  `CAP-DLV-delivery-workflows` section 4.5 and `worker-records.md:9`, which name the direct-mode Host, and with D2;
  `CAP-DLV-human-interaction` sections 1-2 get the same one-clause edit.
- **D6 (item a, Q1)**: no exemption. A direct-mode Host keeps the one `worker` envelope per run, written only when it
  stops for the user or ends the activity, and writes an `answer` envelope only for recorded questions; direction
  that answers no recorded question goes into the documents and the next summary. Guidance states this once in
  `worker-records.md` section 1. Evidence: no gate requires a `worker` envelope, but open questions, problems, their
  holds, the `answer` record and the applied effort exist only through it, and `ADR-orchestration-workers` ("Run
  records and the hold") gives every run one.
- **D7 (item e)**: a worker question's `context` states what the answer decides and what it rests on, briefly, for
  the Host that answers or restates it. `worker-records.md` becomes the guidance statement; the field definition in
  `CAP-DLV-human-interaction` stays its owner.
- **D8 (item f, dropped by the user)**: the UI-shaped request contract stays unchanged (historical Git
  `086c6f856b5512ead64c1ec40c0c007fcf9a8cde:docs/proposals/PROP-host-proactive-guidance/envelopes/answer-01.yaml`,
  `q1`).

### Assumptions

- Bundle self-containment (`agent-asset-writing`) forbids citing repository document IDs in bundle text, so the
  bundle owner states the sequence without naming `CAP-DLV-proposal-acceptance`; that capability stays the normative
  owner unchanged, and the `spec-review-proposal` row of `CAP-HARN-agent-guidance` names the guidance owner.
- `subagents/development-worker.md` needs no edit: it writes the final change report through `envelope.md` section 2,
  which D3 changes, and it already keeps the worker-side "decide inside the agreed scope" rule D2 relies on.

### Risks

- D2 changes Host behavior: a Host could answer a question the user would have decided. The user-only list, the
  "when in doubt, ask" rule and D3's listing at the gate or in the final change report bound it.
