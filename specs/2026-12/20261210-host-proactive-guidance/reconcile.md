---
reconcile_id: REC-host-proactive-guidance
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-human-interaction.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document describes question routing, run records or the acceptance sequence; the change is bundle guidance text with no mechanism"
  domain: "none: no domain model or glossary term changes; Host, worker envelope and answer are existing terms used unchanged"
  operations: "none: no operational procedure, recovery path or runbook changes; no runtime behavior changes (no file under packages/*/src outside bundle text)"
---

# Reconcile: `SPEC-host-proactive-guidance`

## Capabilities

Every edit is non-rule text, as `PROP-host-proactive-guidance-target` section 1 lists; no capability rule changed.

| Document | Edit | Source |
| --- | --- | --- |
| `CAP-DLV-delivery-roles` section 4.1.2 | The Host answers a worker question its held authority settles (`by: host`) and restates the rest for the user (D2) | `skills/spec/references/worker-records.md` §2, `skills/spec-delegate/references/worker.md` Questions |
| `CAP-DLV-workflow-envelopes` section 1.1 | "A run leaves one `worker` envelope (a worker's, or the direct-mode Host's)"; questions go "to the Host or the user" (D5, D6) | `worker-records.md` §1 |
| `CAP-DLV-human-interaction` section 1 | A recorded worker question may be answered by the Host within its authority (D2, D5) | `worker-records.md` §2 |
| `CAP-DLV-human-interaction` section 2 | The `choose` row's Question cell and the paragraph after the table name the Host's answer (`by: host`) in the same `answer` envelope (D2, D5; review-01 finding 4) | `worker-records.md` §2 |
| `CAP-HARN-agent-guidance` skill table | The `spec-review-proposal` row adds "run the acceptance, landing and handoff sequence" (D1) | `skills/spec-review-proposal/SKILL.md` description |

The `context` field definition of `CAP-DLV-human-interaction` (request table, "what it rests on") stays the owner
`worker-records.md` refers to (D7); its text is unchanged. The request contract (40-character title, one renderer,
`TITLE_LIMIT`) is unchanged (D8).

## Planned direction

The four targets hold no `[planned]` rule this change delivers; none was touched.

## Unchanged documents

- `CAP-DLV-proposal-acceptance`: section 4.5 stays the normative owner of acceptance, landing and handoff. The bundle
  cannot cite it (self-containment), so `spec-review-proposal` restates it as procedure and the
  `CAP-HARN-agent-guidance` row names that guidance owner.
- `CAP-DLV-delivery-workflows`: the `worker` row of section 4.5 already names the direct-mode Host; rule
  `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` lists only the effort record of the
  `plan-accept` request; the D3 mark is in the decisions item `workflows/sdd-proposal.md` owns.
- `CAP-DLV-proposal-planning`: rule 28 already names the direct-mode Host as a Planning runner (D4); the
  `Direction tradeoff:` rule stays user-only.
- `ADR-orchestration-workers`: D6 keeps one `worker` envelope per run; no supersession.
- `docs/architecture/`: searched for "question", "worker envelope", "accept-plan" and "handoff" (blueprint section 2);
  no normative line changes.

## Entrypoints

`devkit spec entrypoints derive` pairs the targets with bundle Markdown and test paths only; the four documents were
touched for non-rule wording and gain no doorway file, so no pair was written.

## Measurement (D1)

Word counts of the seven passages (`wc -w`, same passages by their current extents): 1,001 before at `11cc5e0bc`;
999 after: `spec-orchestrate` step 4 26 (was 79), `spec-review-proposal` steps 4-6 242 (P2 137 and P3 51, now
absorbed, plus the landing and direct-acceptance handoff steps), `worktree.md.jinja` section 1 203 (was 210),
`workflow-signals.md` "Human gates" 93 (was 98), `sdd-proposal.md` gate rules 391 (was 382, the D3 mark) and Handoff
bullet 44 (was 44). The restated sequence now lives once; the owner grew by what the other passages dropped.

## Deferred work

- `skills/spec-next/SKILL.md` line 35 and the `planning-worker` description still state the older handoff order and
  user-only questions (review-01 finding 5, outside this unit by Non-Goal 4); reported to the Host as a follow-up.
