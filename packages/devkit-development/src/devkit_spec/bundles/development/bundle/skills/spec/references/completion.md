# Completion and approval policy

Read when approaching review or completion, and before any gate or Git action.

Before reporting completion, classify the Living Spec impact: contracts → capabilities, invariant documents or use cases, structure → architecture, lasting rules → capabilities, invariant documents or architecture with RFC 2119 keywords, decisions that meet the `decision-writing` admission criteria, with the reasons for those rules → an ADR whose Decision Outcome cites each restating ID, recurring human decisions → Intent, other choices → `plan.md`, changed policy → rules or playbooks. A new general rule or reusable procedure is an optional draft; no impact needs a stated reason.

Assess affected design, domain and operations responsibilities using the `design-writing`, `domain-writing` and
`operations-writing` instructions. Reconcile
required changed statements, canonical details and supporting artifacts against their described source identity;
record bounded reasons for unaffected roles in existing plan/reconcile bodies. After a source change, invalidate
its affected comparison evidence and recheck. Keep one normative owner and select useful references only.

## Policy

The SDD context defines the boundaries and their `ask|auto` values. Run `devkit spec policy` before deciding one.
For identified work supply `--task-context JSON`, verify the returned task independently of the current project
default and repeat that check before final verification. Stop on missing or inconsistent evidence.

- An `ask` boundary needs authority for its exact effects; reuse an explicit decision already given instead of asking again.
- `auto` delegates the boundary to the Host after branch checks; report the policy as the authority, never as human approval or review.
- A stale source invalidates the old request: inspect the partial state and authorize only the remaining effects, preserving the source SHA, authority and recovery state.
- Planning integration is part of `plan-accept`; `dev-integration` governs only the final Development result.
- Neither value bypasses branch checks, host restrictions or publication policy, or grants commit or publication authority. Never switch execution routes to evade a host refusal.
- The Host gives approval after validating worker boundaries, committed scope and required checks; workers return that evidence and never ask for business approval.
- Under `ask`, the Host presents the exact source, report, target and effects, obtains the user's conversational decision, then invokes the CLI. CLI invocation alone is not approval, and the CLI does not authenticate the conversation.

### `dev-integration`

- `policy=ask`: present the verified result and obtain the user's OK:
  - Prepare, present the exact scope and integrate after the user's conversational OK by `spec-integrate` step 5.
  - Never write the OK to a file. Pass `--given dev-integration` to each later `devkit workflow next --unit <dir>`, and name the actual conversational or policy authority in the integration report.
  - On an objection, run `devkit workflow return --unit <dir> --to review-refine --note "..."`; an objection about direction is a [close](depth-and-close.md).
- `policy=auto`: once review, reconciliation and required checks pass, `devkit workflow next` lists `[GATE_PASSED: dev-integration ... source=policy]`, which the integration report cites.
  - Shared base `auto` authorizes verified local merge and exact cleanup through `devkit integration integrate` after the final report (`authority: policy`). The CLI reads authority from the retained base. Auto PR execution remains refused.

## Reconciliation evidence

- Set `reconcile.md` to `resolved` only when every target is reflected in the comparison diff or has a waiver of at least 20 non-whitespace characters. A required contract mismatch cannot be waived.
- The rules require each `modified` target to change on the branch (commits since the merge base count) but do not prove semantic impact; compare it yourself.
- Verify the reconciliation with a `reconcile-check` envelope at `living-spec-draft` at every effort ([effort](effort.md), [review loop](review-loop.md)). After review fixes or changed inputs, recheck the impact and return `reconcile.md` to `pending` for new targets.
- Close reconcile findings with a new `reconcile-check` that re-verifies the whole reflection, names the earlier reconcile-check in its summary and repeats each earlier finding still open or waived, a waived one with its waiver reason; cite a resolved finding by the earlier record. The latest `reconcile-check` decides.
- Before integration approval, verify branch content and workflow holds with the source runtime. Integration checks Git effects only. After landing, follow steps 6-9 of the `spec-integrate` skill before reporting delivery complete.

A `session` task follows its workflow's completion conditions; never abandon remaining authorized work for a session time limit. For a task addressing named feedback, follow [source feedback](source-feedback.md).

## Deferred Work Handoff

Before deleting a source proposal or reporting completion, find concrete work the roadmap or final scope explicitly defers.

1. Track incidental items as feedback (`/spec-feedback`) by default. For work explicitly deferred, search for a matching request (`devkit docs search "<topic>" --kind proposal --all-namespaces`) and follow [Backlog](backlog.md) to update its owner or queue a neutral request.
2. Record the source, remaining scope, reason, restart conditions and expected acceptance checks.
3. Cite the destination `FB-...` or `PROP-...` by full ID in `reconcile.md` (a session: its final report), confirmed with `devkit docs resolve <ID>`. A future-work paragraph in a capability or invariant document is no handoff.

Never move required criteria or defects still in the agreed scope to a follow-up to claim completion.

Only when acting as the orchestrated-mode Host after integration, follow [isolated verification](../../spec-orchestrate/references/isolated-execution.md).
