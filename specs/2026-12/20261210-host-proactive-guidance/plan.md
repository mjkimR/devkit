---
id: PLAN-host-proactive-guidance
spec: SPEC-host-proactive-guidance
---

# Technical Plan: `SPEC-host-proactive-guidance` Host-proactive delivery guidance

## 1. Constitution & Invariant Review

- No capability rule and no architecture `MUST` changes, so no ADR is needed. D2 acts under
  `ADR-delivery-approval-and-lifecycle-authority` (autonomous execution within approved scope, escalation of the
  rest); D6 keeps `ADR-orchestration-workers` ("Run records and the hold") as decided.
- `CAP-DLV-proposal-acceptance` section 4.5 stays the normative owner of acceptance, landing and handoff; the bundle
  owner `spec-review-proposal` restates it as procedure. `CAP-DLV-delivery-workflows` rule 2 keeps the
  `sdd-proposal` gate rules authoritative as workflow-definition text, so they keep gate facts.
- Bundle self-containment (`agent-asset-writing`): bundle edits cite no repository document ID and link only the
  bundle's own skills and references.
- Byte budgets: `test_bundle_budgets.py` bounds bundle files; `planning.md` and `worker-records.md` gain at most a few
  short sentences.

## 2. Architecture Overview & Impact

- Target Area: `docs/capabilities/delivery/`
- Target Docs Blueprint: `PROP-host-proactive-guidance-target` (Living Spec targets for this plan and reconcile.md)

Only bundle guidance text, its guidance tests and Living Spec non-rule text change; no Python under `packages/*/src/`
changes (D8).

| Component (under `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`) | Change | AC |
| --- | --- | --- |
| `skills/spec-review-proposal/SKILL.md` | description widens to the acceptance, landing and handoff sequence; procedure steps 4-6 own accept, land and handoff; the closing paragraph is absorbed | AC-01 |
| `skills/spec-orchestrate/SKILL.md` | loop step 4 links the owner; Units names the intent agreement and Planning by the Host in `direct` mode | AC-01, AC-05 |
| `skills/spec/references/worktree.md.jinja` §1 | the Development bullet links the owner and keeps the handoff mechanics | AC-01 |
| `skills/spec-next/references/workflow-signals.md` | `plan-accept` line links the owner; the decline command stays | AC-01 |
| `workflows/sdd-proposal.md` | Handoff bullet corrected; gate rules keep gate facts, mark Host answers in the decisions item | AC-02, AC-04 |
| `skills/spec/references/worker-records.md` | §1 direct-mode records, question `context`; §2 Host answers and the user-only list | AC-03, AC-06 |
| `skills/spec/references/planning.md` step 4, `skills/spec-delegate/references/worker.md` Questions | questions go to the Host, which answers or restates them | AC-03 |
| `skills/spec/references/envelope.md` §2 | the final change report names Development questions the Host answered | AC-04 |
| Living Spec | non-rule edits of `PROP-host-proactive-guidance-target` | AC-07 |

Design, domain and operations: unaffected. No `DESIGN-`, `DOMAIN-` or `OPS-` document states question routing, run
records or the acceptance sequence; the owners are the four capability documents above and the bundle guidance.
Architecture: unaffected per the blueprint's section 2 search of `docs/architecture/`.

### Planned Boundaries:
- `docs/capabilities/delivery/`
- `docs/capabilities/harness/CAP-HARN-agent-guidance.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`
- `packages/devkit-spec/tests/integration/bundles/spec/`

### Excluded Boundaries:
- `docs/decisions/`
- `packages/devkit/src/`
- `packages/devkit-spec/src/devkit_spec/features/`

## 3. Component & Interface Design

Ownership after the change:

```text
skills/spec-review-proposal/SKILL.md   owns accept -> land -> handoff (procedure)
  <- skills/spec-orchestrate/SKILL.md step 4
  <- skills/spec/references/worktree.md.jinja §1   (keeps handoff mechanics and recovery)
  <- skills/spec-next/references/workflow-signals.md   (keeps the decline command)
  <- workflows/sdd-proposal.md Handoff bullet   (gate rules keep gate facts)
skills/spec/references/worker-records.md §2   owns who answers a question (Host or user)
  <- skills/spec/references/planning.md step 4, skills/spec-delegate/references/worker.md Questions
```

## 4. Verification & Test Plan

- Guidance tests: `test_git_operator.py` (pinned acceptance phrases move with their owner) and a new
  `test_host_proactive_guidance.py` for AC-01 to AC-06.
- Word counts of the seven passages before (1,001) and after, recorded in the final change report.
- `uv run devkit rules check`, `uv run devkit generated check`, `uv run devkit sync --check` after `uv run devkit
  sync`, lint and type checks, and `just test-affected`.
