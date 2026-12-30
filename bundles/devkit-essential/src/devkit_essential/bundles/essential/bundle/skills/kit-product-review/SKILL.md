---
name: kit-product-review
description: Reviews a product, service, workflow or proposed capability to decide what to keep, change, combine or stop. Use only when the user explicitly invokes /kit-product-review or $kit-product-review.
---

# Product review

Run only when the user explicitly invokes this skill.
Keep the status quo as an option.
Use authorized evidence and fictional examples without sensitive data.
This skill grants no delegation or implementation authority.
Leave product changes, live actions, publication and contacting people to separate requests.

## Phase 1. Frame the decision

- Even for a named solution, identify the actor, starting point, desired outcome and proof of success.
- Separate binding constraints from conventions and state what may change.
- Find existing paths to the same outcome, even when their names or interfaces differ.
- For each shared decision, identify who can change the result and which rule takes precedence.
- Choose a typical task and an exception that could reverse the decision.
- Use the same cases and success criteria throughout.
- Include whoever takes on downstream work.
- If only a concept exists, use the current workaround as the baseline and label assumptions.
- Ask only when a missing fact would change direction and a conditional recommendation cannot cover it.

## Select a mode

Use the named mode or the smallest route that covers the request.
For raw ideas only, label them unfiltered and stop after phase 3.
For a broad improvement question with no specific deliverable, start with `discover`.
State material scope assumptions.

| Mode | Phases | Decision |
| --- | --- | --- |
| discover | 2 | Rank opportunities to investigate and name gaps in coverage. |
| rethink | 2–6 | Choose between structures and explain where displaced work goes. |
| expand | 3–6 | First sketch the current task and its cost. Identify a capability worth testing and what it adds or replaces. |
| validate | 4 | If the proposal is missing, request it. Otherwise give a verdict. |
| simplify | 5–6 | Find the smallest coherent design with viable recovery. |
| full | 2–7 | Choose a direction and a reversible sequence of experiments and delivery decisions. |

Before recommending several additions together, include phases 5–6 even in `validate` or a custom route.
If a single proposal duplicates an existing capability or splits control over a decision, run phases 5–6
on that overlap before giving the `validate` verdict.

Before phase 5 on any route, reuse the current inventory and check coverage of the typical task and its exception.
If missing evidence could change the comparison, use only the relevant steps of phase 2 to fill those gaps.
If gaps remain, proceed to phase 5 with those facts marked unknown and the affected comparison provisional.

## Run the review

If assigned part of a review, stay within the coordinator's scope and return only that part.
If the user also invoked `kit-orchestrate`, read [coordination](references/orchestration.md) before investigation.
Otherwise work solo, separating evidence gathering from idea generation.

Read only the phases on the selected route.

2. [Discovery](references/current-state.md) — Trace the work, who owns it and where it breaks down.
3. [Divergence](references/divergence.md) — Explore different ways to reach the outcome, including removing work.
4. [Validation](references/validation.md) — Test each option against the cases, constraints and contrary evidence.
5. [Integration](references/integration.md) — Simulate compatible proposals operating together.
6. [Convergence](references/convergence.md) — Compare the baseline, combined design and minimum option through failure and recovery.
7. [Delivery](references/delivery.md) — Plan experiments, migration, verification and rollback.

Cite the most direct evidence for each consequential claim, including its date or revision when available.
Distinguish observations, assumptions, inferences, proposals and unknowns.
Keep projected effects separate from measurements.
If a premise fails, revisit the affected phase before relying on it.

## Choose perspectives

Read only the perspectives that could change the decision, usually one or two.

| Question | Perspective |
| --- | --- |
| Who benefits and what should stop? | [Product](perspectives/product.md) |
| Can people complete the task and recover from failure? | [Interaction](perspectives/ux.md) |
| Are objects or capabilities grouped under the wrong owner? | [Information architecture](perspectives/information-architecture.md) |
| Can a process take over repeated work? | [Automation](perspectives/automation.md) |
| Would a model improve a decision or assist a task? | [AI](perspectives/ai.md) |
| Which boundary should own a behavior or contract? | [Architecture and APIs](perspectives/architecture.md) |
| Which facts, relationships and histories must survive? | [Data model](perspectives/data-model.md) |
| Can people support, diagnose and recover the service? | [Operations](perspectives/operations.md) |

## Return the decision

Lead with the recommendation or the most consequential unknown.
Report the method, evidence limits, strongest counterevidence and next test that could reverse the decision.
For a change, show how the task and exception play out before and after, including costs shifted to others.
Recommend trying a combined design only when the exception has a viable recovery path.
Stop at the requested decision.
Unless asked for another format, reply in chat in the user's language.

## Optional aids

- To map work, use the [inventory](templates/inventory.md).
- To describe an option, use the [proposal](templates/proposal.md).
- To compare options, use the [decision matrix](templates/decision-matrix.md).
- To present the decision, use the [final report](templates/final-report.md).
- For a worked example, see [booking changes](examples/booking.md) for `full` or [webhook retries](examples/webhook.md) for `simplify`.
