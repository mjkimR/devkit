---
id: MAT-subagent-delegation-criteria
created_at: 2026-12-07
---

# [MAT-subagent-delegation-criteria] Subagent composition and delegation criteria

## Research brief

- **Question**: which evidence should govern subagent composition and delegation in devkit: spawn or work inline,
  role granularity, splitting by tool permission or by topic, parallel writers, independent review, brief and
  return design, nesting depth and fan-out size.
- **Deliverable**: compared evidence, candidate delegation criteria, and the devkit rules that rest on judgment only.
- **Intended use**: input to later, separate work that documents delegation criteria (architecture or
  `spec-delegate` guidance). Context for `PROP-generic-subagents`, not a prerequisite for it.
- **Constraints**: personal project; Claude Code is the primary host, Codex and Antigravity secondary; cost-aware.
- **Bound**: one wave of four investigators (vendor guidance, critical and empirical studies, role granularity and
  handoff, internal evidence at `d05e3d38a`), public web read on 2026-12-07. No experiments ran.

Source details, dates and conditions per claim: [sources](sources.md).

## Findings

### 1. Single agent first; delegate independent, sizeable, self-contained work

- Anthropic, OpenAI and Google all default to one agent and add subagents only for independent, sizeable work that
  would flood the main context or can run in parallel ([S1](sources.md#s1), [S5](sources.md#s5),
  [S8](sources.md#s8), [S10](sources.md#s10)).
- Claude Code keeps work inline when it needs back-and-forth, when phases share significant context, when the change
  is quick, or when latency matters ([S1](sources.md#s1)).
- Anthropic's Opus 5 guidance says not to delegate work finishable in a handful of tool calls, not to use subagents
  to double-check one's own work, and to use one subagent where one suffices ([S3](sources.md#s3)).
- Architecture fit decides the outcome. Across 260 configurations with current models, multi-agent setups ranged
  from +81% (decomposable finance analysis) to −70% (sequential planning); SWE-bench Verified was −2% to −15% for
  every variant; above about 45% single-agent success, more agents gave negative returns ([S12](sources.md#s12)).
- Cost multiplies: about 15x chat tokens for Anthropic's research system (vendor claim, [S4](sources.md#s4)); 58% to
  515% token overhead at a matched reasoning budget ([S12](sources.md#s12)).

### 2. Reads parallelize; writes carry implicit decisions

- Vendors and critics converge on read versus write: exploration, tests, triage and review parallelize; concurrent
  edits conflict ([S9](sources.md#s9), [S11](sources.md#s11), [S16](sources.md#s16)).
- A clean textual merge does not mean agreeing decisions: 5-10% semantic conflicts with zero merge failures
  ([S14](sources.md#s14)); devkit's own two-worktree fixture showed a semantic failure without a Git conflict
  (`ADR-worktree-isolated-parallel-workers`).
- The measured mitigation is a central dependency-aware plan, isolated worktrees and test-based integration
  (+25.6 and +14.7 points over a single agent, [S15](sources.md#s15)).

### 3. Independent review helps when it brings external signal

- Prompted self-correction without external feedback often lowers accuracy; tests and execution are what work
  ([S17](sources.md#s17), [S18](sources.md#s18)).
- Judges prefer their own output; much of that preference is justified, but it is harmful exactly where the judge
  erred as generator ([S19](sources.md#s19), [S20](sources.md#s20)).
- A fresh-session same-model reviewer matched a top cross-model reviewer on F1; one of each caught 56.7% of planted
  errors against 42.7% for two same-model reviews ([S21](sources.md#s21), single-author preprint).
- No inspected study compares same-conversation self-review with a fresh-context reviewer on code directly.

### 4. Split by permission and brief; personas add no accuracy

- Persona and expert-role prompts do not reliably improve accuracy and sometimes harm it ([S22](sources.md#s22),
  [S23](sources.md#s23); one unread 2026 preprint disputes this).
- What vendors make enforceable is tool access: Claude Code's documented combinations are read-only analysis, test
  execution with Bash, and code modification without Bash ([S2](sources.md#s2)).
- `tools` limited to Read, Grep, Glob and Bash is not read-only: Bash can still write. Command-level blocking needs
  `permissions.deny`, and the parent's permission mode overrides a subagent's in bypass, acceptEdits and auto modes
  ([S1](sources.md#s1), [S2](sources.md#s2)).
- Codex subagents inherit the parent's sandbox; an agent file's `sandbox_mode` does not override it
  ([S9](sources.md#s9)). A per-agent permission split is enforceable on Claude Code only.
- Subagent descriptions load into every main context; Claude Code warns above 15,000 tokens of descriptions
  ([S1](sources.md#s1)). Fewer, generic definitions cost less listing context.

### 5. Brief and return

- A brief needs an objective, an output format, tool and source guidance, and task boundaries; vague briefs caused
  duplicated work and gaps ([S4](sources.md#s4)).
- A non-fork subagent sees only the spawn prompt: paths, errors and decisions must be in it ([S2](sources.md#s2)).
- Returns are condensed (often 1,000-2,000 tokens), or artifacts are written to files and passed by reference
  ([S4](sources.md#s4), [S6](sources.md#s6)). Cognition argues summaries lose implicit decisions
  ([S11](sources.md#s11), opinion); the read/write split reconciles the two.
- Specification and verification failures dominate multi-agent failure traces ([S13](sources.md#s13)).

### 6. Depth and fan-out

- Claude Code nests three layers by default; ADK task-mode agents must be leaves; no inspected source measures
  quality against depth ([S2](sources.md#s2), [S10](sources.md#s10)).
- Anthropic's research lead spawns 3-5 subagents by default and scales to more than 10 only for complex research
  ([S4](sources.md#s4)). Per-agent benefit thins beyond 3-4 coordinated agents; turns grow superlinearly
  ([S12](sources.md#s12)).
- Several prompts reviewing the same code ("voting") is a named pattern without a measured gain
  ([S5](sources.md#s5)); devkit's one lens fan-out sample was slower (77 s against 33 s) with one extra P3
  finding.

## Internal evidence at `d05e3d38a`

| Class | devkit rules |
| --- | --- |
| Measured | Tool-limited `role-worker` over `general-purpose` (first-call input 36k against 11-16k tokens, `ADR-role-worker-subagent`); the post-landing confirmation measurement is not recorded |
| Experiment or sample | Worktree per concurrent writer (semantic failure without Git conflict); lens fan-out (one sample); waves (fixture timings in milliseconds, no real agent time) |
| Incident-driven | Worker write scope and range validation, base-checkout escape checks, unit split by overlapping scope, role tool lists (scout web access, challenger and reviewer shell), review-round bookkeeping |
| Judgment only | When to use local-orchestrated mode, mandatory initial `code-reviewer` at medium regardless of size, round cap of three, per-effort role counts, nested review depth, adaptive "actively delegate", lens selection |

- Recurring friction in feedback concerns child roles lacking a tool, worker write scope against needed outputs,
  sibling and parallel conflicts, and round bookkeeping.
- No feedback reports token cost, latency, coordinator context loss or excessive nesting.

## Candidate delegation criteria

These are recommendations, not current capability or a delivery commitment.

1. Work inline by default. Delegate when the work is self-contained, returns a summary, and either would flood the
   coordinator's context or runs in parallel with other independent work.
2. Delegate reads freely: research, review and verification with external signal (tests, checks, sources).
3. Delegate writes only with disjoint paths, settled decisions in the brief, and a central integration check that
   runs tests; a clean merge proves nothing about decisions.
4. Use a fresh-context reviewer when the author's own judgment is the risk; prefer executable evidence over a
   reviewer's opinion; do not spawn a subagent to double-check work a check already verifies.
5. Define subagent types by tool permission and keep their descriptions short; give behavior through the brief and
   role files, not through personas or many topic agents.
6. State per host what a permission split enforces: Claude Code per agent (Bash still writes unless denied), Codex
   only through the parent sandbox.
7. Write each brief with objective, output format, tools and sources, and boundaries; return a condensed result or a
   file reference.
8. Fan out to 3-5 children by default; add lenses or rounds only where a recorded miss justifies them.

## Bearing on `PROP-generic-subagents`

- Supported: a few generic subagents split by tool permission with role files passed at spawn (findings 4 and 5).
- Gap to address in Planning: a generic critique with Bash is not read-only on Claude Code. Either accept the
  caller's diff comparison as the guard (current practice) or add a `permissions.deny` or tool-list change.
- Codex cannot give critique a read-only sandbox per agent file; folding `challenger` into a critique that inherits
  the parent sandbox loses nothing enforceable on Codex.

## Open questions

- Does a fresh-context reviewer beat same-conversation self-review on code in devkit's workflows? No direct study.
- Does nesting depth beyond one worker level change quality or cost? No measurement anywhere.
- What does the mandatory medium review catch per run? devkit records findings per envelope but has not tallied them.

## Roadmap

- **Learning**: tally existing `review-*.yaml` envelopes for findings per mandatory initial review, and record the
  pending `role-worker` first-call measurement. Either result can change criteria 4 and 8.
- **Build (conditional on a separate request)**: document the criteria in the architecture or `spec-delegate`
  guidance after `PROP-generic-subagents` lands, citing this material.

Status: complete
