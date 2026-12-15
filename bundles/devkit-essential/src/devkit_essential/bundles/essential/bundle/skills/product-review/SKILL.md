---
name: product-review
description: Review a product, service, workflow or proposed capability to decide what to keep, change, combine or stop. Use only when the user explicitly invokes /product-review.
---

# Product review

Run only when the user explicitly invokes this skill.
Keep doing nothing as an option.
Use authorized evidence and fictional examples without sensitive data.
This skill grants no delegation or implementation authority.
Leave product changes, live actions, publication and contacting people to separate requests.

## 1. Frame the decision

- Describe who needs which outcome, where they start and how to recognize success, even if they named a solution.
- Separate binding constraints from conventions and state what may change.
- Choose a typical task and a consequential exception that could reverse the decision.
- Use the same cases and success criteria throughout, including whoever absorbs downstream work.
- If only a concept exists, use the current workaround as the baseline and label assumptions.
- Ask only when a missing fact would change direction and a conditional recommendation cannot cover it.

## Select a mode

Honor the named mode or choose the smallest route that covers the request.
For a broad request for improvements, start with `discover`.
State material scope assumptions.
After framing, read only the phases in the selected route.

| Mode | Phases | Decision |
| --- | --- | --- |
| discover | 2 | Rank opportunities to investigate and name gaps in coverage. |
| rethink | 2–6 | Choose between different structures and explain where displaced work goes. |
| expand | 3–6 | First sketch the current task and its cost. Identify a capability worth testing and what it adds or replaces. |
| validate | 4 | Accept, revise or reject a supplied proposal. If it is missing from context, request it. |
| simplify | 5–6 | Find the smallest coherent design with viable recovery. Fill inventory gaps with phase 2 first. |
| full | 2–7 | Choose a direction and a reversible sequence of experiments and delivery decisions. |

Before recommending several additions together, include phases 5–6 even in `validate` or a custom route.
If the user requests raw ideas only, label them unfiltered and stop after generating them.

## Run the review

If the user also invoked `orchestrate`, read [coordination](references/orchestration.md) before investigation.
Otherwise work solo, separating evidence gathering from idea generation.
If assigned part of a review, follow the coordinator's scope and return only that part.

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
Report the method used, limits of the evidence, strongest counterevidence and the next test that could reverse the decision.
For a change, show how the task and exception play out before and after, including costs shifted to others.
Recommend trying a combined design only when the exception has a viable recovery path.
Stop at the requested decision and reply in chat in the user's language unless asked for another format.

For optional structure, use the [inventory](templates/inventory.md) to map work, [proposal](templates/proposal.md)
to describe an option, [decision matrix](templates/decision-matrix.md) to compare alternatives or
[final report](templates/final-report.md) to present a decision.
For a worked example, read [booking changes](examples/booking.md) for a full review or
[webhook retries](examples/webhook.md) for simplification.
