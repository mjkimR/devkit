---
id: MS-human-decisions
title: Preserve human decisions across agent changes
summary: "People set project values, feature trade-offs and durable commitments. Agents apply those choices without repeat approval and surface cumulative changes to outcomes or protected discretion."
status: done
created_at: 2026-12-25
depends_on: []
---

# [MS-human-decisions] Preserve human decisions across agent changes

## Goal

People decide which project values guide the work (Steering), which trade-offs a feature makes and what
agents remain free to choose (Intent), and which shared behavior rules are durable commitments (Invariants).
Agents use those decisions to resolve recurring choices without asking again. This advances guidance delivery
and workflow orchestration in `ARCH-01-introduction-and-goals` §1 while keeping context bounded as in §2.

## Exit condition

- From a project or package feature, a reader can follow each applicable decision to one authoritative source.
  The reader can tell who may change it independently of the file type. Each invariant document owns all
  behavior rules for its subject, including those agents may revise within the human decision.
- The Host and each delegate receive the decisions relevant to their work before choosing how to proceed.
  For the same small bug fix, two runs demonstrate the distinction from request through verified result.
  In adaptive development, the Host can fix and test it directly or delegate it (`ADR-adaptive-host-discretion`).
  With explicit `/orchestrate` and subagents available, the coordinator delegates the fix and its test together
  when no decision separates them (`ADR-active-orchestrate-delegation`).
- In both cases, review compares the cumulative effect of successive edits with the last human decision.
  It surfaces a requirement to delegate every Adaptive fix and a size exemption that lets the coordinator
  keep the entire `/orchestrate` fix inline. The person can see which freedom or outcome would change.
  An implementation change that preserves both proceeds without another approval.
- The existing documents and guidance of devkit itself follow the changed system, applied in one pass after
  `SPEC-invariant-documents` is delivered. Agents choose the extent and finish this (user, 2026-12-26).
- Reminder for the user: the other repositories that use devkit have adopted the changed system, in one pass after
  `SPEC-invariant-documents` is delivered. The user checks this and closes the milestone; agents start no work for it
  and do not close the milestone on their own (user, 2026-12-26).

## Non-goals

- **Scope Excluded**: Adding approval gates or requiring human review of every behavior rule.
- **Scope Excluded**: Revising the accepted ownership of behavior rules in `SPEC-invariant-documents` or
  imposing one delegation policy on both cases.

## Verification

Two controlled runs exercised the same small repair. The Adaptive Host fixed it directly. The explicit
orchestration run assigned the fix and its test together. Independent cumulative review surfaced both
losses of discretion described above. The checks establish the behavior of these examples only.

After the devkit adoption, the owner selected five consumer repositories and confirmed the review.
All 1,681 moved files were accounted for across ai-workspace, g-foundation, g-scavenger-crew,
g-wasteland-gunsmith and g-workshop-mercenary. Each passed synchronization and strict decision lookup.
The Mercenary verification passed after correcting the playtest fixtures and restoring both art guide
paths in the pinned Studio CLI. No proposal was assigned directly to this milestone.

## Completion review

Decomposition: confirmed
Direct proposal work: confirmed
