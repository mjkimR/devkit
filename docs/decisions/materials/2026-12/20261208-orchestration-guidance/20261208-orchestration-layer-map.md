---
id: MAT-orchestration-layer-map
created_at: 2026-12-08
---

# [MAT-orchestration-layer-map] Orchestrator stance against devkit's delivery layers

This is the Q3 point-by-point map, taken at worktree HEAD `48489abd8` from the two scout returns of the first Planning
turn (historical Git `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/envelopes/scout-01.yaml`, historical Git `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/envelopes/scout-02.yaml`). The reference input is the owner's `/orchestrate` skill
(`../setup-scripts/modules/agents/skills/orchestrate/SKILL.md`). It has five stance points and no procedure. Its
`meta.yaml` and `agents/openai.yaml` disable implicit invocation on all three hosts.

Path keys: `S` = `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle`, `D` =
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle`, `A` =
`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle`.

## 1. Delivery channels

- The only always-on channel is a `kind = "guidance"` fragment in the root `AGENTS.md` block. Each fragment holds at
  most 300 bytes of list items (`packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/fragments.py:18`).
- Bundle constitutions (`devkit get-context <bundle>`) and instructions load on demand. The docs constitution is read
  only "before document work" (`D/guidance/docs-pointer.md`).
- `docs` is auto-selected, and its `core` preset already owns the generic subagents (`CAP-DOCS-document-model`
  "Document asset distribution"). `adaptive-dev` is opt-in.
- Fragments project only to the root `AGENTS.md`, which every supported host reads. devkit writes no `CLAUDE.md`.

Second Planning turn: the user rejected a root `AGENTS.md` fragment (historical Git `27cba0dfb31a492034ec737da261b4579496e36b:docs/proposals/PROP-orchestration-guidance/envelopes/answer-01.yaml`, `q1`). The stance
ships as the model-invocable `orchestration` skill in `docs:core`, which projects to all three hosts as a skill.

## 2. Point-by-point map

| Stance point | Covered today | Contradicted or weakened in practice | Spec or adaptive layer adds |
| --- | --- | --- | --- |
| P1 Delegate the execution | `S/skills/spec-orchestrate/SKILL.md.jinja:13,19`: split and keep decisions, one turn per worker. `A/AGENTS.md:11`: delegate useful separable work. | The orchestrator runs shared formatting, builds and every required exit (`SKILL.md.jinja:34`). The Host fixes review findings (`S/skills/spec-delegate/SKILL.md:50`). | A single writer per worktree (`CAP-DLV-delivery-workflows` rule 16). The git-operator split. |
| P2 Keep context lean | One line per unit (`SKILL.md.jinja:24`). Payload, not narrative (`spec-delegate/SKILL.md:33`). `D/subagents/scout.md:25`. | The Host reads committed diffs and range evidence by design (`spec-delegate/SKILL.md:44`). Lens reports are merged by the Host. | Envelope fields. The five-item wave journal. |
| P3 Parallelize independent tasks | Waves are parallel unless current evidence overlaps (`SKILL.md.jinja:14`). Lens fan-out at every effort. Concurrent scouts (`planning-worker.md.jinja:34`). | The main gap: an unmarked tasks checklist is sequential (`S/skills/spec-tasks/SKILL.md:33`), future evidence serializes before handoff, a localized change keeps one reviewer, and splits come out coarse (one leaf per package). | Wave check-graph validation (`CAP-DLV-spec-bundles` rule 11). |
| P4 Avoid conflicts | Strongly covered: the canonical-path overlap check, literal write scopes, the union check, snapshot pairs (`CAP-DLV-delivery-workflows` rules 20-21, `CAP-DLV-delivery-roles` rules 6-7). `A/.../references/orchestration.md:5`. | Without writer attribution, a sibling edit to an admitted file cannot be attributed. | Everything in the "covered" column. The stance has no equivalent. |
| P5 Do not duplicate | Wait for every nested role (`development-worker.md.jinja:38-39`, `D/subagents/role-worker.md:36`). A reviewer reruns only missing or stale checks. | The orchestrator reruns every required exit on the combined tree. This is an independence check, not redone work, but a reader of the stance sees duplication. | Independence checks on actual ranges. |

## 3. Generic restatements to replace with a citation

1. "Wait for every nested role": `S/subagents/planning-worker.md.jinja:33`, `S/subagents/development-worker.md.jinja:38-39`.
2. "Run read-only scouts concurrently for independent questions": `S/subagents/planning-worker.md.jinja:34`.
3. The generic part of the split rule (independent work in parallel, conflicting files serialized) and the
   one-line-per-unit return: `S/skills/spec-orchestrate/SKILL.md.jinja:14,24`.
4. "Give the role only the payload": `S/skills/spec-delegate/SKILL.md:33`.
5. "Actively delegate useful separable work": `A/AGENTS.md:11`, `A/skills/adaptive-dev/SKILL.md:23`.

The following stay as layer additions: literal write scopes, snapshot pairs, the wave journal, envelopes, the Tier
A/B/C boundaries, sync-output admission, the emergency commit, writer attribution and the git-operator split. The
implementer's "Do not delegate" (`S/roles/implementer.md:14`) is a leaf boundary, not the stance. It stays.

## 4. Boundary with PROP-wave-verification-tiers

- This proposal does not edit `SKILL.md.jinja:34` (between-wave verification), `CAP-DLV-delivery-workflows` rules 22
  and 24, the wave-journal statuses, `recovery.md` or the implementer payload's expected-failure list. They belong to
  `SPEC-wave-verification-tiers`.
- Split granularity (P3's coarse splits) also belongs to `SPEC-wave-verification-tiers`. The base stance states only
  "as finely as disjoint write scopes allow", which matches the user's settled sizing rule.
- If this proposal lands first, the sibling's edits to `spec-orchestrate` can cite the base stance for steps 3-4. If
  it lands second, Development re-runs the restatement scan on that base. The §3 list is pinned to HEAD `48489abd8`
  and misses split lines the sibling adds (challenger round 1, finding 5).
