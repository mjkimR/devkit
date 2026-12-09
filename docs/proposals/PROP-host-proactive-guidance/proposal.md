---
id: PROP-host-proactive-guidance
title: Host-proactive delivery guidance
summary: 'Make Host guidance proactive: settle the direct-mode Host''s own records, Host-answered worker questions, proposal Planning by the Host in orchestrated mode and one owner for the accept, land and handoff sequence.'
status: draft                         # draft | reviewing | accepted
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

Split out of `PROP-host-only-delivery-model` (its Phase 3) in that proposal's Planning turn 1, because these items
stand without retiring the Host-less topology and change Host behavior, so they need their own evaluation. Every item
below is open; Planning settles requirements. Line citations were measured at that branch's HEAD `2d1132e1d` and need
a first-turn recheck.

## 1. Background & Hypothesis

Every current delivery has a Host (the user's main agent). Guidance still treats the Host mostly as a relay: it
writes its own records in direct mode, forwards worker questions to the user, delegates Planning to a worker in
orchestrated mode and reads the accept, land and handoff sequence in several restated places.

Hypothesis: letting the Host act on what it can judge, and giving each sequence one owner, shortens delivery and
cuts repeated text without weakening recovery from committed records.

## 2. Technical Spike Questions

- **Q1 (direct-mode records)**: does a direct-mode Host get a full exemption from writing its own `worker` and
  `answer` envelopes, or keep a lightweight record for context-loss recovery? Reviewers of the original discussion
  disagreed.
- **Q2 (proposal Planning by the Host)**: may the Host run proposal Planning itself in orchestrated mode instead of
  always delegating to a `planning-worker` (`skills/spec/references/planning.md:3` names only the direct-mode Host or
  a `planning-worker`)? "Inline Planning" in `spec-orchestrate`
  (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/SKILL.md.jinja:15`) is a
  different activity, the Host's intent agreement for session and spec depth, and is not in question.
- **Q3 (Host answers)**: which worker questions may the Host answer itself (`by: host`, already allowed for decisions
  within approved scope in `worker-records.md:58`), and which must reach the user (scope, contract or
  acceptance-criteria changes)?

## 3. Proposed Design & Impact

- (a) Direct-mode Host records (Q1): `skills/spec/references/worker-records.md` section 1-2 and
  `CAP-DLV-delivery-workflows` (the worker row near line 483).
- (b) Host-answered worker questions (Q3); escalate to the user only for scope, contract or acceptance-criteria
  changes.
- (c) Proposal Planning by the Host in orchestrated mode (Q2).
- (d) One owner for the accept, land and handoff sequence: restated in seven passages, about 828 words
  (`spec-orchestrate` step 4, `spec-review-proposal` step 4 and closing, `skills/spec/references/worktree.md.jinja`
  section 1, `spec-next` workflow-signals "Human gates", `sdd-proposal` gate rules). Make `spec-review-proposal` the
  owner and link from the others; the `needs_recovery`/no-rerun rule stays with the owner.
- (e) Worker question `context` is written for the Host and kept brief (today "for a reader who has not seen the
  work", `worker-records.md:24`).
- (f) Relax the UI-shaped request contract in `CAP-DLV-human-interaction` (title of at most 40 characters at line 55,
  enforced as `TITLE_LIMIT = 40` in `packages/devkit/src/devkit_agt/features/workflow/models/requests.py:17`; the
  one-renderer clause at line 27).

### Sequencing

- `SPEC-challenger-and-planning-direction-balance` has landed and changed `skills/spec/references/planning.md`
  (lines 29-37), `CAP-DLV-proposal-planning` and `CAP-DLV-delivery-workflows`; read the landed text, not the older
  step numbering (rechecked in `PROP-host-only-delivery-model` Planning turn 2).
- After the chosen scope of `PROP-host-only-delivery-model`: item (d) edits `spec-review-proposal` step 4 and the
  `spec-next` workflow-signals passage, which that proposal's Phase 1 and Jinja collapse also edit; item (d) also
  meets that proposal's restatement of `accept-plan` as the single Planning route.

### Risks

- Items (a) to (c) change Host behavior, not only text; (a) weakens recovery from committed records if the exemption
  is full.

## 4. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept` after Planning, or `--direct` for an eligible draft in
  Backlog; handed off to a spec bundle on `dev-host-proactive-guidance`; the proposal is deleted there and its
  decisions become ADRs.
- On Rejection: one base commit deletes the proposal and keeps what is still useful, with the user's decision and
  reason in its message; `plan-host-proactive-guidance`, if created, is discarded unmerged.
