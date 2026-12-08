---
id: MAT-orchestration-guidance-moonshot
created_at: 2026-12-08
---

# [MAT-orchestration-guidance-moonshot] Moonshot pass for the orchestrator guidance

The first Planning turn spawned the native `moonshot` subagent (claude-code status `native`). Its brief held only the
goal, the success outcomes, the three hard invariants and the settled constraints (absorb the stance so its feel
survives, finest split by disjoint write scopes, size by waves only with no subagent-count cap, explicit-only skills
never suggested, owner's skill unchanged). It received no repository paths, capabilities or conventions. It made no
tool calls.

## 1. Return (condensed by section; wording kept where it carries the idea)

### Design A (primary): stance kernel plus strict deltas

- One short host-neutral kernel is the always-on base layer of every root instruction file and names no skill. Its
  clauses: (1) plan and decide, and delegate exploration, implementation, test runs, research and review; (2) ask for
  conclusions with evidence pointers, and delegate a check rather than pulling a file into your own context to verify
  a worker; (3) partition by write scope, put every disjoint task in the same wave, serialize only real data
  dependencies, with no worker cap and waves as the only sizing unit; (4) concurrent workers never share write scopes,
  while read scopes may overlap; (5) once delegated, wait and do not peek; (6) delegation never widens authority, so
  workers inherit the secret-handling and destructive-operation limits and briefs carry no secret values; (7) a
  degradation clause.
- The spec layer is rewritten as "kernel plus deltas": persisted wave records, mandatory reviewer passes, gates,
  final report. Verification is split: read-only reviewer subagents gather the evidence in parallel, and the
  orchestrator keeps the acceptance verdict. Layering rule: deltas may add gates and records but never lower
  parallelism below what disjoint write scopes allow.
- Worker-side reinforcement: every installed subagent definition gets a return contract (conclusion first, evidence
  pointers, files touched, no dumps).
- Degradation: without subagents, keep the same discipline in sequence. Write the brief, execute it as a bounded
  episode, close it with a written conclusion, and plan from the conclusion only.
- Assumptions A1-A6: every host reads an always-on instruction file the toolkit can append to; the spec text can be
  restated as deltas without command changes; subagent files accept free body text; per-host files come from one
  source; near-duplicate text beside the owner's skill is harmless; parallel read-only reviewers are affordable.

### Design B: write-scope ledger as scheduler

- Before delegating, list `task -> write set, read set, depends-on`. Waves are a greedy colouring of the overlap
  graph. Split a task further whenever its write set can be partitioned. The same ledger lives in the main context in
  light work and is persisted as the wave record in the strict layer.
- Variant B2: each worker claims its write set in its first output line, and the orchestrator rejects edits outside
  the claim.
- Assumptions: scopes can be estimated at file or directory granularity in advance; a write-set field is optional if
  the wave record is a published format.

### Design C: headless fan-out on hosts without subagents

- On a host without subagents but with a shell, launch non-interactive agent CLI processes (`claude -p`, `codex exec`
  or similar) as workers, each writing only its conclusion. Opt-in only, within existing shell permission. No secrets
  in briefs, no env dumps, no destructive operations.
- Assumptions: an authenticated headless CLI is installed; background processes are allowed; cost tolerates N
  processes.

### Design D: session-start injection

- Inject the kernel through a session-start hook where a host supports one, with the static block as the canonical
  fallback. Additive and optional.

### Further ideas

A narrow proportionality floor (do hands-on work only for the minimal reads needed to write a brief); a "conclusion
budget" (verdict plus about 15 evidence lines); a 3-5 line wave-complete checkpoint to plan the next wave from;
spec-layer trust inversion (a fresh reviewer verifies each writer, and the orchestrator only arbitrates); a self-test
that the kernel text exists in each host file; single-source per-host rendering.

Its own gaps: which instruction files each host reads, whether wave records are published formats, whether host
renderings share a source, whether subagent files allow free body text.

## 2. Divergence classification against the Planning design

The Planning design compared against: two `docs:core` guidance fragments in the root `AGENTS.md` block carrying the
stance itself (`proposal.md` §3), host-neutral, cited as the base by spec and adaptive-dev, with spec safety additions
and between-wave verification left as they are (`MAT-orchestration-layer-map`). Design A's core (one always-on
host-neutral kernel that names no skill, with stricter layers on top) matches the Planning design. It is not counted
as a divergence.

| # | Divergence | Class | Route |
| --- | --- | --- | --- |
| 1 | A(2): delegate the check rather than reading a worker's files yourself | no better | "Take back conclusions, not file dumps" covers the generic case. The spec Host's diff inspection is a deliberate independence check (`MAT-orchestration-layer-map` P2). |
| 2 | A(6): an authority and secrets clause in the kernel | lacked context | Authority and secret limits already bind every role through the constitutions and role contracts, and the 300-byte fragment budget has no room for a restatement. |
| 3 | A: verification split (reviewers gather evidence, orchestrator decides) | lacked context | Independent reviewer roles exist already. Between-wave verification belongs to `SPEC-wave-verification-tiers`. |
| 4 | A: layering rule "deltas never lower parallelism below the disjoint-scope maximum" | rule-forced | `spec-orchestrate` serializes on future evidence before handoff, and keeps tools with unbounded outputs with the orchestrator (`CAP-DLV-delivery-workflows` rule 21). Raised as question `q3`. |
| 5 | A: return contract added to every subagent definition | lacked context | The docs subagents already define conclusion-first returns (`scout`, `reviewer`, `role-worker`). |
| 6 | A: degradation clause for hosts without subagents | lacked context | Every supported host has at least an emulated subagent route (`CAP-DIST-agent-projections`). |
| 7 | B: ledger scheduling algorithm in the kernel | no better | Does not fit the fragment budget. The spec layer already persists literal write scopes. |
| 8 | B: "split a task further whenever its write set can be partitioned" | genuinely better, no rule blocks it | Adopted as a Planning decision: the second fragment says "as finely as disjoint write scopes allow". |
| 9 | B2: worker claims its write set up front | no better | The spec layer's literal scopes and union check already cover it. |
| 10 | C: headless agent CLI processes as workers | no better | No supported host lacks subagents. Extra processes sit outside the host's permission and cost model. |
| 11 | D: session-start hook injection | no better | The root `AGENTS.md` block is already loaded every turn on every host. |
| 12 | Proportionality floor | genuinely better or worse by owner taste, no rule blocks it | Proposal Q4 already flagged it for decision. Raised as question `q2`. |
| 13 | Conclusion budget of about 15 lines | lacked context | The host's own agent tool guidance and each subagent's return contract set return shape. |
| 14 | Wave-complete checkpoint summary | no better | The spec journal covers it. Outside spec, the stance's "conclusions, not dumps" covers it. |
| 15 | Spec trust inversion (fresh reviewer per writer) | lacked context | The `code-reviewer` and lens fan-out already supply independent review. Verification ownership belongs to the sibling proposal. |
| 16 | Self-test that the kernel exists in each host file | no better | Development tests fragment projection in the docs bundle integration tests as usual. |
| 17 | Single-source per-host rendering | lacked context | Fragments are already single-source, and every host reads the same root `AGENTS.md`. |

No lacked-context divergence rests on a fact missing from the Living Spec. Every fact cited above is in
`CAP-DIST-agent-projections`, `CAP-DIST-manifest-spec`, `CAP-DOCS-document-model` or `CAP-DLV-delivery-workflows`.

Fold (second Planning turn): the user kept divergence 4 out (`q3` a: no parallelism floor) and divergence 12 out
(`q2` a: no limit line). Divergence 8 stays adopted; the stance moved from guidance fragments into the `orchestration`
skill (`q1`), so the fragment-budget reasons in rows 2 and 7 no longer bind, and their classification is unchanged.

divergences 17, raised 2, adopted 1
