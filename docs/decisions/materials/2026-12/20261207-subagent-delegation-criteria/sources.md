# Sources for `MAT-subagent-delegation-criteria`

Read on 2026-12-07. Class: **vendor** (official guidance or vendor-run evaluation), **study** (measured, with its
conditions), **opinion** (practitioner argument without data). Results from older models may not transfer.

## S1

Claude Code docs, "Create custom subagents", <https://code.claude.com/docs/en/sub-agents> (undated; Claude Code
v2.1.x). **vendor**. Use a subagent when a side task would flood the main conversation, to enforce tool
restrictions, or for self-contained work returning a summary; stay inline for back-and-forth, shared multi-phase
context, quick changes or latency. Descriptions load into context; startup warns above 15,000 tokens of
descriptions. Limiting `tools` to Read, Grep, Glob and Bash still allows writes through Bash; block commands with
`permissions.deny`. At least 20 concurrent subagents; nesting three layers by default
(`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`).

## S2

Claude Agent SDK, "Subagents", <https://code.claude.com/docs/en/agent-sdk/subagents> (TS SDK v0.3.219+, Py SDK
v0.2.127+). **vendor**. A non-fork subagent receives only the Agent tool's prompt string from the parent, plus its own
system prompt, project `CLAUDE.md`, a git status snapshot and tool definitions. Tool combinations: read-only analysis
(Read, Grep, Glob), test execution (Bash, Read, Grep), code modification (Read, Edit, Write, Grep, Glob, no Bash).
`permissionMode` yields to the parent's bypass, acceptEdits or auto mode. Remove `Agent` from `tools` to stop nesting.

## S3

Anthropic, "Prompting Claude Opus 5", "Controlling subagent spawning",
<https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5> (undated).
**vendor**, model-specific. Delegation is worthwhile for independent, sizeable tracks and multiplies cost on small
tasks; suggested instruction: do not delegate work finishable in a handful of tool calls, do not use subagents to
double-check your own work, use one subagent where one suffices. Opus 5 handles writer-verifier patterns well.

## S4

Anthropic Engineering, "How we built our multi-agent research system",
<https://www.anthropic.com/engineering/multi-agent-research-system> (2025-06-13). **vendor** (internal eval).
Opus 4 lead with Sonnet 4 subagents +90.2% over single Opus 4 on breadth-first research; token usage explains 80% of
BrowseComp variance; multi-agent uses about 15x chat tokens. Most coding has fewer parallelizable tasks. Brief needs
objective, output format, tool and source guidance, boundaries. Default 3-5 parallel subagents; more than 10 only
for complex research. Outputs written externally and passed by reference.

## S5

Anthropic Engineering, "Building effective agents", <https://www.anthropic.com/engineering/building-effective-agents>
(2024-12-19). **vendor**. Find the simplest solution; add complexity only when it demonstrably improves outcomes.
Orchestrator-workers for unpredictable subtasks such as multi-file changes; "voting" where several prompts review the
same code, without a measured gain.

## S6

Anthropic Engineering, "Effective context engineering for AI agents",
<https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents> (2025-09-29). **vendor**.
Subagents return condensed summaries, often 1,000-2,000 tokens; note-taking and file identifiers as channels;
multi-agent fits complex research with parallel exploration.

## S7

OpenAI Agents SDK, "Agent orchestration", <https://openai.github.io/openai-agents-python/multi_agent/> (undated).
**vendor**, opinion. Agents as tools when a manager owns the answer; handoffs when routing is part of the workflow;
"specialized agents that excel in one task"; code orchestration is more predictable in speed, cost and performance.

## S8

OpenAI, "A practical guide to building agents",
<https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/> (PDF 2025-04-07, page
2026-01-15). **vendor**. Maximize a single agent first; split for complex branching logic or overlapping tools;
improve tool names and descriptions before splitting.

## S9

OpenAI Codex docs, "Subagents", <https://learn.chatgpt.com/docs/agent-configuration/subagents> (undated).
**vendor**. Parallel agents for read-heavy work (exploration, tests, triage, summarization); concurrent edits
conflict; subagents cost more tokens; local Codex delegates only when asked or instructed. Subagents inherit the
parent sandbox; an agent file's `sandbox_mode` does not override it. No depth limit documented.

## S10

Google ADK 2.0, "Collaborative workflows", <https://adk.dev/workflows/collaboration/>; "Parallel agents",
<https://adk.dev/agents/workflow-agents/parallel-agents/>. **vendor**. Task and single-turn subagents run in isolated
session branches; task-mode agents must be leaves; parallel branches share session state through distinct output
keys.

## S11

Cognition (Walden Yan), "Don't Build Multi-Agents", <https://cognition.com/blog/dont-build-multi-agents>
(2025-06-12). **opinion**. Share full context and traces; actions carry implicit decisions; parallel subagents
produce mismatched work even with shared context; Claude Code-style subagents answering well-defined questions
without writing code are acceptable.

## S12

Kim et al., "Towards a Science of Scaling Agent Systems", arXiv:2512.08296 (v1 2025-12-09, v3 2026-04-08),
<https://arxiv.org/abs/2512.08296>. **study**: 260 configurations, 6 benchmarks, GPT-5, Gemini 2.x and Claude Sonnet
3.7-4.5, matched at about 4,800 reasoning tokens per trial. Range +80.8% (Finance-Agent) to −70% (PlanCraft);
SWE-bench Verified (20-instance subset) −2.1% to −14.9%. Token overhead: independent 58%, decentralized 263%,
centralized 285%, hybrid 515%. Negative returns above about 45% single-agent success; benefit thins beyond 3-4
agents. Error amplification 17.2x independent against 4.4x centralized (trace level).

## S13

Cemri et al., "Why Do Multi-Agent LLM Systems Fail?" (MAST), arXiv:2503.13657 (v3 2025-10-26),
<https://arxiv.org/abs/2503.13657>. **study**: 1,600+ traces, 7 frameworks, GPT-4-class and Claude 3.7 models,
14 failure modes in system design, inter-agent misalignment and verification. Gains over single agents "often
minimal"; verifiers often check superficially. Traces come from fixed role-play frameworks, not orchestrator plus
bounded workers.

## S14

Pugachev, "CodeCRDT", arXiv:2510.18893 (2025-10-18), <https://arxiv.org/abs/2510.18893>. **study**, single author:
600 trials; zero merge failures with 5-10% semantic conflicts; speed +21.1% to −39.4% by task structure.

## S15

Geng and Neubig, "Effective Strategies for Asynchronous Software Engineering Agents" (CAID), arXiv:2603.21489
(v2 2026-07-08), <https://arxiv.org/abs/2603.21489>. **study**: central dependency-aware manager, isolated git
worktrees, test-verified merges; +25.6 (PaperBench) and +14.7 (Commit0) points over a single agent. No naive-parallel
baseline inspected.

## S16

LangChain (Harrison Chase), "How and when to build multi-agent systems" (2025-06-16). **opinion**. Read actions
parallelize more than write actions; context engineering is the shared problem.

## S17

Huang et al., "Large Language Models Cannot Self-Correct Reasoning Yet", ICLR 2024, arXiv:2310.01798,
<https://arxiv.org/abs/2310.01798>. **study**, GPT-3.5/4 and Llama-2: intrinsic self-correction lowered accuracy
(GPT-4 GSM8K 95.5 to 89.0); debate lost to self-consistency at equal responses; recommends external feedback.

## S18

Kamoi et al., "When Can LLMs Actually Correct Their Own Mistakes?", TACL 2024, arXiv:2406.01297,
<https://arxiv.org/abs/2406.01297>. **study** (survey): self-correction works with reliable external feedback or
large-scale fine-tuning, not prompted self-feedback.

## S19

Panickssery, Bowman and Feng, "LLM Evaluators Recognize and Favor Their Own Generations", arXiv:2404.13076,
<https://arxiv.org/abs/2404.13076> (2024-04). **study**, GPT-4 and Llama 2: self-preference correlates with
self-recognition.

## S20

Chen et al., "Do LLM Evaluators Prefer Themselves for a Reason?", arXiv:2504.03846 (v3 2025-12),
<https://arxiv.org/abs/2504.03846>. **study**, 7 model families: much self-preference is justified; harmful
self-preference persists where the judge erred; reasoning before judging reduces it.

## S21

Song, "When Does a Second Model Help? Cross-Model Review in LLM Verification", arXiv:2610.01471 (v2 2026-10-06),
<https://arxiv.org/abs/2610.01471>. **study**, single-author preprint: 30 artifacts, 150 planted errors, 900 sessions;
fresh same-model reviewer and top cross-model reviewer show no significant F1 difference; findings overlap 41.2%
(Jaccard); one of each finds 56.7% against 42.7% for two same-model reviews. No same-session condition.

## S22

Zheng et al., "When 'A Helpful Assistant' Is Not Really Helpful", EMNLP Findings 2024, arXiv:2311.10054,
<https://arxiv.org/abs/2311.10054>. **study**: 162 personas, 2,410 factual questions; personas do not improve
performance and their effect is largely random. Factual QA only.

## S23

Basil, Mollick et al., "Prompting Science Report 4", arXiv:2512.05858 (2025-12-05),
<https://arxiv.org/abs/2512.05858>. **study**, abstract read: expert personas had no significant effect on GPQA
Diamond and MMLU-Pro; low-knowledge personas harmed. A 2026 preprint (arXiv:2603.20225, not read) disputes the null
persona result.
