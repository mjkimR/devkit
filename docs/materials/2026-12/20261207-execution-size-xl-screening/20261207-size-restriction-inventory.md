---
id: MAT-size-restriction-inventory
created_at: 2026-12-07
---

# [MAT-size-restriction-inventory] Size- and estimate-driven restrictions across the lifecycle

Inventory taken at worktree HEAD `f0d0bc6ff` (main `3c28196ba`) for the user's trust-based direction: `size` is a rough estimate that internal workers and orchestrators may adjust, and size- or estimate-driven restrictions should be loosened broadly. The test applied is the repository guardrail principle (`AGENTS.md` Guardrails): keep a check only at a boundary where it prevents a concrete failure with a meaningful consequence, such as secrets, destructive operations or a published compatibility contract. Source: historical Git `08651da91f692ebac55de76a6bdd7a6b5ed2c2ff:docs/proposals/PROP-execution-size-xl-screening/envelopes/scout-03.yaml`. Paths are repository-relative; `B/` stands for `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`.

## Findings

- Code enforces `size` only through `size_blocker` (`packages/devkit-spec/src/devkit_spec/base/axes.py:29`), its two callers (`features/proposals/usecases/accept.py:159-160`, `features/delivery/usecases/attach.py:113-116`) and the `sdd-proposal` intent exit (`B/workflows/sdd-proposal.md:22-23`, evaluated by `packages/devkit/src/devkit_agt/features/workflow/services/evaluation/primitives.py:55-62`).
- Everything else is guidance: Backlog routing, ordering, reclassification, the decomposer trigger and the Planning return.
- No code or guidance ties Development, waves, leaf dispatch, retries, effort, review or integration to size. The review-side statements are negations: size alone never lowers review (`B/skills/spec/references/effort.md.jinja:29`, `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md:157-175` rule 15, `docs/decisions/2026-11/20261102-review-loop.md:116-121`).
- No accepted ADR establishes the XL gate. It lives in `CAP-DLV-proposal-planning` rules 13-14 and bundle text. `ADR-proposal-acceptance` rejected a size limit for direct acceptance (`docs/decisions/2026-10/20261022-proposal-acceptance.md:114-117,226`), so the direct-path XL refusal in `accept.py:159-160` already contradicts it.
- `needs_decompose: true` is a recorded split decision, not an estimate. It is checked at attach, plain and composed plan-accept, both handoffs and direct acceptance.

## Inventory and recommendation

| # | Stage | Location | What it blocks or routes | Why it exists | Enforced by | Recommendation |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Planning entry | `B/workflows/sdd-proposal.md:22-23,104` | intent-proposal exit unmet unless size is absent/S/M/L; XL and typos cannot start Planning | one spec and one task kind per proposal (`CAP-DLV-proposal-planning.md:170-180`) | code (workflow) | **Remove** the size condition; the exit no longer reads size. Decomposition stays on `needs_decompose`. |
| 2 | Planning attach | `features/delivery/usecases/attach.py:113-116` | `worktree start plan-<slug>` refused for a nonaccepted draft with XL or a malformed size | same | code | **Remove** the size clause; keep the `needs_decompose` refusal (`:111-112`). |
| 3 | Direct acceptance / repair | `features/proposals/usecases/accept.py:157-160` | `accept --direct` and repair refuse XL (`SPEC_PROPOSAL_NOT_ELIGIBLE`) | none recorded; contradicts `ADR-proposal-acceptance:226` | code | **Remove** the size blocker; keep `needs_decompose` and every other blocker. Restores the ADR. |
| 4 | Size predicate | `base/axes.py:23-38` | shared predicate for 1-3 | — | code | **Remove** `size_blocker` once no caller remains; keep `SIZES` only if a reader needs the enum. |
| 5 | Planning return | `B/skills/spec/references/planning.md:12-13` | Planning returns a proposal whose size is not absent/S/M/L | same as 1 | guidance | **Loosen**: return only when the work must be split or carries `needs_decompose: true`; a size value never triggers it. |
| 6 | Backlog gate text | `B/skills/spec/references/backlog.md.jinja:14,17-24` | "The XL size gate": XL cannot start Planning, agents must not edit size, decomposer `needs_input` on XL means mis-sizing | same | guidance | **Remove** the gate section; replace with an advisory screen. Anyone may revise an estimate. |
| 7 | Session reclassification | `B/skills/spec/references/backlog.md.jinja:58` | a queued `size: XL` draft cannot be reclassified to a session | XL needs several specs | guidance | **Loosen**: drop the XL clause; keep `needs_decompose`, `supersedes` and depth-escalation refusals. |
| 8 | spec-next eligibility | `B/skills/spec-next/references/next-work.md:9,22-23`; `docs/capabilities/harness/CAP-HARN-agent-guidance.md:460` | XL drafts are never recommended and are listed as "decompose first" | same | guidance | **Loosen**: drop the size condition; keep the `needs_decompose` exclusion. |
| 9 | spec-next ordering | `B/skills/spec-next/references/next-work.md:17`; `CAP-HARN-agent-guidance.md:231`; `docs/decisions/2026-11/20261102-roadmap-and-milestones-ledger.md:316` | ranks by priority, then size, then date | recommendation order | guidance | **Keep**: ordering blocks nothing. |
| 10 | Decomposer | `B/subagents/decomposer.md:32,39` | children must stay below XL; returned child size only S/M/L; `needs_input` when the draft cannot get below XL | XL means "split" | guidance | **Loosen**: split by independent goals or task kinds, never to reach a size; any size per child. |
| 11 | Template and size table | `B/templates/proposal.md:9-11`; `docs/capabilities/delivery/CAP-DLV-proposal-planning.md:330` (§4.3) | XL defined as "two or more specs; decompose before Planning" | definition | guidance | **Replace** with the four execution bands as an advisory estimate. |
| 12 | Skill route | `B/skills/spec/SKILL.md.jinja:51`; `B/skills/spec/references/proposals-catalog.md:29`; `B/skills/spec-delegate/references/payload.md:21` | "judge size against the XL definition", XL as decompose-first | definition | guidance | **Loosen** to the advisory wording. |
| 13 | target-docs advice | `docs/capabilities/delivery/CAP-DLV-proposal-planning.md:298-302` | target-docs recommended for M/L | documentation advice | guidance | **Keep**: it is a recommendation, and the real requirement is a capability-rule change. |
| 14 | Depth wording | `B/skills/spec/references/classification.md:11` | "Large but clear work is spec" | depth by what must be settled | guidance | **Keep**: depth is not size (`ADR-proposal-acceptance:65`). |
| 15 | Default size | `features/proposals/usecases/scaffold.py:336` | new drafts get `size: M` | default | code (default) | **Keep**. |
| 16 | `needs_decompose` refusals | `attach.py:111-112`; `features/delivery/usecases/native_plan_accept.py:147-149`; `features/proposals/usecases/handoff.py:382-385`; `features/delivery/usecases/native_handoff.py:165-168`; `accept.py:157-158` | a proposal explicitly returned for splitting cannot be planned, accepted or handed off | a recorded user/Planning split decision; handing it off would create a spec for the wrong unit | code | **Keep**: it guards a recorded decision, not an estimate. |
| 17 | Development, waves, retries, effort, review, integration | `B/skills/spec/references/effort.md.jinja:9-31`; `B/skills/spec-orchestrate/SKILL.md.jinja:8,28-40`; `features/worker/services/wave_graph.py:66-74`; `B/workflows/sdd-spec-feature.md:116,164` | none size-based | — | — | **No change**. State explicitly that an estimate never gates Development, so a later rule does not add one. |

## Out of scope: review fan-out (owned by a separate review fan-out proposal)

No size- or estimate-tied restriction on reviewer count, round count or lens fan-out exists. The related text is round and fresh-reviewer rules at `high` effort (`B/skills/spec/references/review-loop.md:9-15`) and the "size alone is insufficient" negations above. Nothing is listed for the Host to move.

## Not verified

- Behavior was read from source, not executed; project overrides under `.devkit/overrides/` were not inspected.
- `native_plan_accept.py:143-146` collects unmet workflow checks; whether the intent exit's size condition shows there at runtime was not traced. Recommendation 1 removes the condition either way.
- devkit-viewer and other packages were not searched for size display; display is descriptive only.
