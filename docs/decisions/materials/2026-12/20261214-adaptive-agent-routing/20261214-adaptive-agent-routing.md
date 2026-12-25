---
id: MAT-adaptive-agent-routing
created_at: 2026-12-14
---

# [MAT-adaptive-agent-routing] When to reuse a scout or add a research lead

## Recommendation

Keep the Host as the default dispatcher in adaptive development. Let it choose how much work to split at
runtime. Reuse a scout for a follow-up on the same evidence when the runtime permits it. Reserve a research
lead for a branch that needs its own investigation plan and synthesis. A permanent intermediary has no
demonstrated advantage for routine lookups.

This is advice for a maintainer choosing defaults. The user requested a literature and practice review and
ruled out a local benchmark on cost and time grounds. No design has been adopted. The review stopped once
the current contract, competing results and conditions for changing the recommendation were clear.
Public sources were inspected on 2026-12-14. They provide examples and comparisons, not adoption statistics.

## What the package already decides

At revision `1556e41b635aa81e58dd73d24fa5b126bb4b1632`, see `CAP-DLV-adaptive-development` and
`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/delegation.md`
under “Choose and partition”, “Kernel roles” and “Hub-only collaboration”.

The Host can work inline and select roles for independently checkable results. Roles return only to the Host.
A missing dependency goes back as `needs_input`. The Host obtains the result and dispatches the dependent
task again with that input. The Host owns integration and final validation. Concurrent writers have separate
worktrees and exclusive scopes or run in sequence. Scout here means a read-only lookup function. The kernel
lists planner, clarifier, implementer, reviewer and documenter. Extensions can add roles.

This checkout uses SDD. The observations concern the adaptive source contract. No active adaptive session
was tested. Both worker-created scouts and a researcher dispatching writers would change that contract.

## Which decision matters for which workload?

Who starts a call, how long its history survives and who resolves disagreements are separate choices.
A reusable role definition can start fresh each time. A paused thread can retain useful evidence without
supervising anyone. A temporary lead can supervise one investigation and then finish.

| Situation | Suggested routing | Cost or reason to reconsider |
| --- | --- | --- |
| One nearby definition or a tightly coupled next step | Current agent checks inline | Explaining the question can cost more than looking it up. |
| Independent searches with noisy logs | Host gives each a distinct question and asks for evidence locations, conclusion and uncertainty | Protects Host context. Total tokens can rise through repeated setup and duplicate searches. |
| Follow-up on the same revision, sources and hypothesis | Continue the same thread if available, or pass source locations and prior attempts to a fresh agent | Recheck stale facts. Use fresh eyes for an independent challenge. |
| Several workers need the same answer | Host commissions one lookup and supplies the same versioned result to dependents | Saves duplicate discovery without a new manager. The Host can become a queue. |
| Workers repeatedly stop for unrelated local facts | Consider worker-initiated, bounded read-only lookups only if Host round trips dominate | Requires a contract change, runtime support, limits on duplicate work and actual tool permissions. |
| One branch repeatedly reconciles conflicting sources and chooses follow-up investigations | Give one researcher responsibility for a synthesis first. Consider temporary nested dispatch if this branch blocks unrelated Host work | An extra handoff can lose evidence and delay every call. Keep final acceptance and writer authority explicit. |

For example, if two implementers need the same compatibility rule, the Host can ask once for the rule,
revision, exceptions and evidence, then pass that answer to both. If they instead need unrelated local
definitions, each can read its own files. A lead earns its place when it decides which disputed claim to
test next and returns a defensible answer. Forwarding two lookups adds a round trip.

## What the evidence supports

### Context and cost

- [KC and Budathoki, EMNLP 2026, Table 2](https://aclanthology.org/2026.emnlp-main.738.pdf#page=6)
  compared successors on 181 interrupted coding cases. Against repository state alone, raw traces cut
  median agent events by 57–59% and notes by 20–46% across three models. Cumulative prompt tokens fell
  42–63% across context-bearing conditions. These are successor costs. The experiment did not compare a
  continuously running scout or measure end-to-end latency. Preserve access to prior evidence when work overlaps.
- [Anthropic, long-running applications](https://www.anthropic.com/engineering/harness-design-long-running-apps)
  describes resets that helped with premature stopping on Sonnet 4.5 and a continuous session with compaction
  on Opus 4.5. The model and harness changed. This is weak support for any fixed reset schedule.
- [Claude Code, subagents](https://code.claude.com/docs/en/sub-agents) describes nested delegation subject
  to depth and tool limits, and fork prompt-cache reuse when parent context is needed. A fresh context can
  reduce irrelevant history while costing more to rebuild relevant history.
  [Codex, subagents](https://developers.openai.com/codex/subagents/) documents follow-ups, added token
  usage and inherited sandbox settings. A role description alone cannot enforce read-only access.
  Neither product's capabilities override the adaptive delegation rules.

### Coordination and quality

- [Kim et al., v3, Figure 2 and Appendix F](https://arxiv.org/html/2512.08296v3)
  report lower average SWE-bench Verified performance for all four multi-agent arrangements than for a
  single agent. The benchmark used 20 instances per configuration. Comparable iteration ceilings leave
  actual spending variable. This cautions against forcing a team for every issue.
- [DeLM, v3, section 3.3 and Table 5](https://arxiv.org/html/2606.10662v3)
  gives a counterexample. With Gemini 3 Flash on SWE-bench Verified, two peers using shared state and a queue
  reached 63.72% versus 55.26% for a dynamic central manager, AOrchestra. Both averaged $0.24 per task.
  Peer solutions were scored individually. A system that must select and integrate one patch still has
  work to do. Shared state, protocol and evaluation differ from the previous study. Neither experiment
  isolates permission to launch a scout.
- [Anthropic Research](https://www.anthropic.com/research/multi-agent-research-system) uses a lead to
  plan, delegate and synthesize broad searches. Ambiguous briefs duplicated work. The adaptive Host already
  fills the lead position for a single investigation. The report does not test adding a second manager.
- [Cursor, Scaling long-running autonomous coding](https://cursor.com/blog/scaling-agents) describes
  subplanners for large projects, stalled peer coordination and a separate integrator becoming a bottleneck.
  This supports conditional hierarchy at scale. Its experiments do not establish a benefit for small tasks.
- [OpenAI, orchestration guidance](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/)
  distinguishes central synthesis from transferring control to a peer. It suggests splitting when complex
  instructions or overlapping tools cause errors. This is practice guidance, with no measured threshold.

## Conditional next steps

No setting change or benchmark is needed to use the current default. If guidance is later revised, make the
brief answer four questions. What independent result is needed? What evidence is already available and at
which revision? When should the agent stop? What should it return and who accepts it?

If an ordinary task reveals repeated discovery, share the evidence first. If independent work instead waits
on Host relays, revisit local read-only delegation. If unresolved contradictions consume the Host's attention,
revisit a temporary lead. A standing lead would require recurring, durable research state across tasks and a
way to invalidate stale findings. The user has made no decision to change authority or persistence.

Status: complete

Open question — Which cost dominates in actual use, rediscovery, waiting for the Host or reconciling evidence?
No reviewed source isolates the three designs on the same adaptive workload.

Next investigation — Only if delays recur, inspect an existing example for the dominant cost before choosing
a change. No new instrumentation or comparative run is a prerequisite.
