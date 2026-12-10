---
id: SPEC-host-proactive-guidance
title: Host-proactive delivery guidance
summary: 'Make Host guidance proactive: settle the direct-mode Host''s own records, Host-answered worker questions, proposal Planning by the Host in orchestrated mode and one owner for the accept, land and handoff sequence.'
status: planned
created: 2026-12-10
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-host-proactive-guidance] Host-proactive delivery guidance

## 1. Problem Statement & Motivation

Handed off from proposal PROP-host-proactive-guidance on 2026-12-10.
- **Preserved Materials**: `docs/materials/2026-12/20261210-host-proactive-guidance`
- Target Docs Blueprint: `PROP-host-proactive-guidance-target` (Living Spec targets for this plan and reconcile.md)

Split out of `SPEC-host-only-delivery-model` (its Phase 3) in that proposal's Planning turn 1, because these items
stand without retiring the Host-less topology and change Host behavior, so they need their own evaluation. Planning
turn 1 rechecked every citation at HEAD `d628014c4`; evidence is in
`docs/materials/2026-12/20261210-host-proactive-guidance/20261210-host-proactive-guidance-evidence.md` (historical Git `086c6f856b5512ead64c1ec40c0c007fcf9a8cde:docs/proposals/PROP-host-proactive-guidance/envelopes/scout-01.yaml`, historical Git `086c6f856b5512ead64c1ec40c0c007fcf9a8cde:docs/proposals/PROP-host-proactive-guidance/envelopes/scout-02.yaml`).

### 1. Background & Hypothesis

Every current delivery has a Host (the user's main agent). Guidance still treats the Host mostly as a relay: it
writes its own records in direct mode, forwards worker questions to the user, delegates Planning to a worker in
orchestrated mode and reads the accept, land and handoff sequence in several restated places.

Hypothesis: letting the Host act on what it can judge, and giving each sequence one owner, shortens delivery and
cuts repeated text without weakening recovery from committed records.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Host-proactive delivery guidance so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- **Q1 (direct-mode records)**: settled by the proposal's driver ("without weakening recovery from committed
  records"), decision D6 below. No gate requires a `worker` envelope, but open questions, problems, their holds on
  `plan-accept` and the handoff, the `answer` record (`--answers-to` needs a `worker` envelope with questions) and the
  applied effort exist only through it (materials section 2), and `ADR-orchestration-workers` ("Run records and the
  hold") gives every run one. A full exemption fails the driver (historical Git `086c6f856b5512ead64c1ec40c0c007fcf9a8cde:docs/proposals/PROP-host-proactive-guidance/envelopes/challenger-01.yaml` finding 4).
- **Q2 (proposal Planning by the Host)**: settled by evidence, decision D4 below. The mode is chosen per activity
  (`skills/spec-orchestrate/SKILL.md:8`), and no rule forbids the Host from running one proposal's Planning in `direct`
  mode while it orchestrates other units. "retain inline Planning" (`skills/spec-orchestrate/SKILL.md:15`) is the
  session and spec intent agreement (`skills/spec/references/classification.md:17-22`), not proposal Planning.
- **Q3 (Host answers)**: settled by the proposal's stated driver and existing scope rules, decision D2 below.
  `by: host` is defined (`skills/spec/references/worker-records.md:59`), yet every passage routes worker questions to
  the user (`worker-records.md:49`, `skills/spec/references/planning.md:45`,
  `skills/spec-delegate/references/worker.md:70`, `CAP-DLV-delivery-roles` section 4.1.2).

Paths starting with `skills/` or `workflows/` are under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`.

### 3. Proposed Design & Impact

#### Planning decisions

- **D1 (item d, one owner for accept, land and handoff)**: `spec-review-proposal` owns the guidance statement of the
  sequence and links `CAP-DLV-proposal-acceptance` section 4.5 for its rules; it absorbs its own closing paragraph.
  `spec-orchestrate` loop step 4, `skills/spec/references/worktree.md.jinja` section 1 (acceptance part),
  `skills/spec-next/references/workflow-signals.md` "Human gates" and the `sdd-proposal` Handoff stage bullet link the
  owner instead of restating it. `sdd-proposal` gate rules are workflow-definition text
  (`CAP-DLV-delivery-workflows` rule 2) and keep the gate facts only. Each fact unique to one passage (materials
  section 1 table) survives at the owner or at the passage that owns its subject (handoff mechanics stay in
  `worktree.md.jinja`, the decline command in `workflow-signals.md`). The stale "Merge the Planning branch ... then run
  handoff" sentence (`workflows/sdd-proposal.md:105`) is corrected: the Planning merge is an `accept-plan` effect.
  Measured at HEAD the seven passages hold 1,001 words (the draft's 828 is stale); Development records before and
  after counts of the same passages.
- **D2 (item b, Host-answered worker questions)**: the Host answers a delegated worker's question itself, `by: host`,
  when the authority it already holds settles it: in Planning, the proposal's stated drivers or the user's settled
  decisions rank the options (the test of `planning.md` step 3 for tradeoffs); in Development, the answer stays inside
  the agreed goal, scope, contract and acceptance criteria (`classification.md:21`). It restates for the user, in the
  one round, every question that changes goal, scope, contract or acceptance criteria, any `Direction tradeoff:`
  question (unchanged, `CAP-DLV-proposal-planning` rule 32), any question carrying a `challenger` `Decision needed:`
  finding, any approval-boundary decision and any choice that needs the user's preference or knowledge the records do
  not hold; when in doubt it asks. Authority: autonomous execution within approved scope with escalation of the rest
  (`ADR-delivery-approval-and-lifecycle-authority`). The recording run writes the Host's answers in the same `answer`
  envelope as the user's. A question the Host can settle this way is also one the worker should have settled itself
  (`classification.md:21`, `planning.md` step 3); the worker-side text keeps that rule and D2 catches the rest.
- **D3 (from `moonshot`, adopted)**: the existing "decisions made in this Planning" item of the `plan-accept`
  request (`workflows/sdd-proposal.md:111`) marks each question the Host answered (`by: host`), and the final change
  report (`skills/spec/references/envelope.md` section 2, written by the `development-worker` or the direct Host)
  lists the Development questions the Host answered. No engine request JSON changes; `CAP-DLV-delivery-workflows`
  rule **`activity-effort` sets the review, never the floor** lists only the effort record of that request and stays
  unchanged. Under `plan-accept = "auto"` no request is shown, so the final change report is where the user sees them.
- **D4 (item c)**: no new mode or rule. Guidance states that an orchestrating Host may run a proposal's Planning
  itself by choosing `direct` mode for that activity, with the `direct` records and worktree rules; the ambiguous
  "retain inline Planning" in `spec-orchestrate` names the intent agreement explicitly. `planning.md:3` and
  `CAP-DLV-proposal-planning` rule 28 already name the direct-mode Host as a runner and stay unchanged.
- **D5 (item a, consistency)**: `CAP-DLV-workflow-envelopes` section 1.1 ("a run of delegated work", "the questions
  it puts to a person") is aligned with the `worker` row of `CAP-DLV-delivery-workflows` section 4.5 and
  `worker-records.md:9`, which name the direct-mode Host, and with D2 (questions go to the Host, which answers or puts
  them to the user); `CAP-DLV-human-interaction` sections 1-2 get the same one-clause edit.
- **D6 (item a, Q1)**: no exemption. A direct-mode Host keeps the one `worker` envelope per run, written only when it
  stops for the user or ends the activity (`worker-records.md:9`), and writes an `answer` envelope only for recorded
  questions; direction that answers no recorded question goes into the documents and the next summary
  (`worker-records.md:65`). Guidance states this once in `worker-records.md` section 1 so a direct Host does not mirror
  further worker paperwork.
- **D7 (item e)**: a worker question's `context` states what the answer decides and what it rests on, briefly, for
  the Host that answers or restates it. `worker-records.md:24` becomes the guidance statement and refers to the field
  definition in `CAP-DLV-human-interaction` (Answer fields, "what it rests on"), which owns it.

- **D8 (item f, dropped by the user)**: the UI-shaped request contract stays unchanged: the 40-character title limit
  and the one-renderer clause of `CAP-DLV-human-interaction` and `TITLE_LIMIT` in the workflow engine
  (historical Git `086c6f856b5512ead64c1ec40c0c007fcf9a8cde:docs/proposals/PROP-host-proactive-guidance/envelopes/answer-01.yaml`, `q1`). No UI renderer in the repository consumes requests and no driver or cost evidence
  backed the change; the workflow engine path leaves `owns`.

#### Impact

- Guidance (spec bundle): `skills/spec/references/worker-records.md`, `skills/spec/references/planning.md`,
  `skills/spec/references/envelope.md`, `skills/spec-delegate/references/worker.md`, `skills/spec-orchestrate/SKILL.md`,
  `skills/spec-review-proposal/SKILL.md` (body and description, which widens to the acceptance, landing and handoff
  sequence), `skills/spec/references/worktree.md.jinja`, `skills/spec-next/references/workflow-signals.md`,
  `workflows/sdd-proposal.md`, `subagents/development-worker.md`.
- Tests: `packages/devkit-spec/tests/integration/bundles/spec/test_git_operator.py` (lines 187-195 pin the wording of
  `spec-orchestrate` step 4 and `spec-review-proposal` step 4); the pinned phrases move with their owner.
- Living Spec: non-rule edits only, listed in `target-docs.md`.
- Architecture: unaffected. `docs/architecture/` states the modes (`ARCH-04-delivery-strategy`,
  `ARCH-04-2-delivery-policy`) and holds no question-answering, run-record or acceptance-sequence rule; D4 adds no
  mode.
- Code: none. Development changes guidance, one guidance test and Living Spec text only (D8).

#### Sequencing

- `SPEC-host-only-delivery-model` and `SPEC-challenger-and-planning-direction-balance` have landed (`status:
  completed`, no `dev-` branch); this turn read their landed text. No other proposal follows or blocks this one.

#### Risks

- D2 changes Host behavior: a Host could answer a question the user would have decided. The user-only list, the
  "when in doubt, ask" rule and D3's listing at the gate or in the final change report bound it.

### 4. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept-plan` after Planning, or `--direct` for an eligible draft in
  Backlog; handed off to a spec bundle on `dev-host-proactive-guidance`; the proposal is deleted there and its
  decisions become ADRs.
- On Rejection: one base commit deletes the proposal and keeps what is still useful, with the user's decision and
  reason in its message; `plan-host-proactive-guidance`, if created, is discarded unmerged.

