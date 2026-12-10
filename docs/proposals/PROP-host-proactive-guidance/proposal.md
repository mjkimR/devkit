---
id: PROP-host-proactive-guidance
title: Host-proactive delivery guidance
summary: 'Make Host guidance proactive: settle the direct-mode Host''s own records, Host-answered worker questions, proposal Planning by the Host in orchestrated mode and one owner for the accept, land and handoff sequence.'
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-09
target_area: delivery/
priority: medium                      # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - delivery/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/
    - packages/devkit/src/devkit_agt/features/workflow/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-host-proactive-guidance] Host-proactive delivery guidance

Split out of `SPEC-host-only-delivery-model` (its Phase 3) in that proposal's Planning turn 1, because these items
stand without retiring the Host-less topology and change Host behavior, so they need their own evaluation. Planning
turn 1 rechecked every citation at HEAD `d628014c4`; evidence is in
`materials/20261210-host-proactive-guidance-evidence.md` (`envelopes/scout-01.yaml`, `envelopes/scout-02.yaml`).

## 1. Background & Hypothesis

Every current delivery has a Host (the user's main agent). Guidance still treats the Host mostly as a relay: it
writes its own records in direct mode, forwards worker questions to the user, delegates Planning to a worker in
orchestrated mode and reads the accept, land and handoff sequence in several restated places.

Hypothesis: letting the Host act on what it can judge, and giving each sequence one owner, shortens delivery and
cuts repeated text without weakening recovery from committed records.

## 2. Technical Spike Questions

- **Q1 (direct-mode records)**: does a direct-mode Host get a full exemption from writing its own `worker` and
  `answer` envelopes, or keep a lightweight record? Evidence (materials section 2): no gate requires a `worker`
  envelope, but open questions, problems, their holds on `plan-accept` and the handoff, the `answer` record
  (`--answers-to` needs a `worker` envelope with questions) and the applied effort exist only through it. Open for the
  user (question `q1`).
- **Q2 (proposal Planning by the Host)**: settled by evidence, decision D4 below. The mode is chosen per activity
  (`skills/spec-orchestrate/SKILL.md:8`), and no rule forbids the Host from running one proposal's Planning in `direct`
  mode while it orchestrates other units. "retain inline Planning" (`skills/spec-orchestrate/SKILL.md:15`) is the
  session and spec intent agreement (`skills/spec/references/classification.md:17-22`), not proposal Planning.
- **Q3 (Host answers)**: settled by the proposal's stated driver and existing scope rules, decision D2 below.
  `by: host` is defined (`skills/spec/references/worker-records.md:59`), yet every passage routes worker questions to
  the user (`worker-records.md:49`, `skills/spec/references/planning.md:45`,
  `skills/spec-delegate/references/worker.md:70`, `CAP-DLV-delivery-roles` section 4.1.2).

Paths starting with `skills/` or `workflows/` are under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`.

## 3. Proposed Design & Impact

### Planning decisions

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
- **D2 (item b, Host-answered worker questions)**: the Host answers a worker question itself, `by: host`, when the
  answer stays inside the agreed goal, scope, contract and acceptance criteria (the criterion of
  `classification.md:21`) and the recommended or an offered option settles it from the committed records. It restates
  for the user, in the one round, every question that changes goal, scope, contract or acceptance criteria, any
  `Direction tradeoff:` question (unchanged, `CAP-DLV-proposal-planning` rule 32), any approval-boundary decision and
  any choice that needs the user's preference or knowledge the records do not hold; when in doubt it asks. The
  recording run writes the Host's answers in the same `answer` envelope as the user's.
- **D3 (from `moonshot`, adopted)**: the `plan-accept` request and the final change report list the questions the Host
  answered (`by: host`) with their decisions, so the user reviews them at the gate without a separate round.
- **D4 (item c)**: no new mode or rule. Guidance states that an orchestrating Host may run a proposal's Planning
  itself by choosing `direct` mode for that activity, with the `direct` records and worktree rules; the ambiguous
  "retain inline Planning" in `spec-orchestrate` names the intent agreement explicitly. `planning.md:3` and
  `CAP-DLV-proposal-planning` rule 28 already name the direct-mode Host as a runner and stay unchanged.
- **D5 (item a, consistency regardless of q1)**: `CAP-DLV-workflow-envelopes` section 1.1 ("a run of delegated work")
  is aligned with the `worker` row of `CAP-DLV-delivery-workflows` section 4.5 and `worker-records.md:9`, which name
  the direct-mode Host.

### Open items (question round of turn 1)

- (a) Direct-mode Host records: `q1`.
- (e) Worker question `context` written for the Host: `q2`. Today "for a reader who has not seen the work"
  (`worker-records.md:24`) and "what it rests on" (`CAP-DLV-human-interaction`, Answer fields) differ.
- (f) The UI-shaped request contract (`CAP-DLV-human-interaction`: title at most 40 characters, the one-renderer
  clause; `TITLE_LIMIT = 40` in `packages/devkit/src/devkit_agt/features/workflow/models/requests.py:17`, enforced on
  question titles in `services/envelope/model.py:252-253`): `q3`. No UI renderer in the repository consumes requests.

### Impact

- Guidance (spec bundle): `skills/spec/references/worker-records.md`, `skills/spec/references/planning.md`,
  `skills/spec-delegate/references/worker.md`, `skills/spec-orchestrate/SKILL.md`, `skills/spec-review-proposal/SKILL.md`,
  `skills/spec/references/worktree.md.jinja`, `skills/spec-next/references/workflow-signals.md`,
  `workflows/sdd-proposal.md`.
- Living Spec (non-rule edits unless q1 to q3 add rule drafts): `CAP-DLV-delivery-roles` section 4.1.2 (the Host
  restates worker questions), `CAP-DLV-workflow-envelopes` section 1.1, `CAP-DLV-delivery-workflows` section 4.5;
  `CAP-DLV-human-interaction` only if q2 or q3 includes it.
- Architecture: unaffected. `docs/architecture/` states the modes (`ARCH-04-delivery-strategy`,
  `ARCH-04-2-delivery-policy`) and no question-answering or acceptance-sequence rule; D4 adds no mode.
- Code: none unless q3 includes (f).

### Sequencing

- `SPEC-host-only-delivery-model` and `SPEC-challenger-and-planning-direction-balance` have landed (`status:
  completed`, no `dev-` branch); this turn read their landed text. No other proposal follows or blocks this one.

### Risks

- D2 changes Host behavior: a Host could answer a question the user would have decided. The user-only list, the
  "when in doubt, ask" rule and D3's review at the gate bound it.
- A full exemption under q1 weakens recovery of open questions after context loss (materials section 2).

## 4. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept-plan` after Planning, or `--direct` for an eligible draft in
  Backlog; handed off to a spec bundle on `dev-host-proactive-guidance`; the proposal is deleted there and its
  decisions become ADRs.
- On Rejection: one base commit deletes the proposal and keeps what is still useful, with the user's decision and
  reason in its message; `plan-host-proactive-guidance`, if created, is discarded unmerged.
