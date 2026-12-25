# SDD entry evidence

Inspected `cf167b95497da6f799158c7f80a466092c9617f1`. The two read-only scouts shared
an unchanged worktree snapshot. Paths below start at `packages/devkit-spec/src/devkit_spec/`
unless prefixed by `docs/`. These are source observations. Development runs the proposed matrix.

## Evidence and disposition

- Both scouts identified the early route. `bundles/spec/bundle/AGENTS.md.jinja:3-7`,
  `bundles/spec/bundle/guidance/spec-pointer.md:1` and `bundles/spec/bundle/skills/spec/SKILL.md.jinja:12-14`
  use the project approach. Change all three and the corresponding resume and delegation guidance.
- `features/policy/usecases/inspect.py:58` and `features/policy/services/lifecycle.py:14-19`
  inspect the root. The latter has eight calls. Under `features/proposals/usecases/` they are
  `specs.py:385`, `scaffold.py:635,774`, `accept.py:248,388` and `handoff.py:358`.
  Under `features/delivery/usecases/` they are `native_plan_accept.py:313` and
  `native_handoff.py:128`. Follow the callback at `native_plan_accept.py:262` into the source
  checkout. The shared policy dependency already exists for proposals, delivery and governance
  (`.devkit/architecture.toml:123-129`).
- `features/governance/services/applicability.py:58-80` checks prior anchors, while
  `features/proposals/usecases/handoff.py:574-589` removes the proposal. Check the actual
  successor before reporting a loss. Preserve `features/delivery/usecases/attach.py:57-65`
  and `features/delivery/usecases/cleanup.py:61-70` for generic validation and scoped cleanup.
- Scout 01 surfaced stale provider guidance in `docs/development/reference/spec.md:94-100`.
  `CAP-DLV-project-policy#defaults` and `ADR-post-merge-verification` remove that requirement.
  Retain the supported asset pair at lines 125–126 and correct the provider sentence.
- Inbound reference checks covered `ADR-task-approach`, `CAP-HARN-agent-guidance`,
  `CAP-DLV-project-policy` and `CAP-DLV-delivery-workflows`. The worker supplemented the paged
  harness result with `-n 0` and checked `CAP-DLV-spec-bundles`, `CAP-DLV-proposal-authoring`,
  `CAP-DLV-proposal-acceptance`, `CAP-DLV-proposal-handoff`, `CAP-GOV-spec-rules` and
  `CAP-DLV-sdd-baseline-adoption`. Preserve `ADR-delivery-classification`, `ADR-document-system`
  and `ADR-delivery-approval-and-lifecycle-authority`. The latter keeps authority with the Host.
  `SPEC-task-approach-policy` is completed. No branch refresh or history migration is needed.

## Planning worker comparison

| Option | Immediate work | Recurring cost and reversibility | Judgment |
| --- | --- | --- | --- |
| Minimal change, teach the router and leave the command guard alone | Change guidance only | Easy to reverse, but the first proposal still fails at `scaffold.py:635` | Fails explicit SDD delivery |
| Separate selector per command | Pass a short flag to each operation | Repeats the choice and loses origin on retry. A published flag becomes another compatibility promise. | Fails the settled no-switch requirement |
| Target structure, carry the shared continuation through policy and mutations | Thread one optional input through CLI, library and composed calls | One validator and no stored format to migrate. Callers must retain evidence and the optional input becomes public. | Selected for continuity through handoff and sessions under `ADR-task-approach` |

The user settled task-local selection and the prerequisite already chose explicit evidence.
No open direction or screen design remains. No separate architecture or decision revision follows.

## Challenger follow-up

`CAP-DLV-proposal-planning` retains exits without handoff. The pre-commit rules gate sees
the index before message processing (`CAP-GATE-commit-gates`), so a commit trailer alone
cannot distinguish authorized withdrawal from loss there. A command-scoped declaration
covers that check. The trailer carries the same disposition for later CI. Check the correct
parent because `packages/devkit-agt/src/devkit_agt/features/rules/repositories/workspace/snapshot.py:128-149`
uses the HEAD tree for staged comparison and the merge base for CI. A generic deletion
exception would also admit unrelated losses.

`features/delivery/usecases/native_plan_accept.py:377-393` emits a separate handoff command.
Forwarding evidence only within one process would strand this continuation on Adaptive.
Check both the JSON command and text action against the recovered task after final checks.
