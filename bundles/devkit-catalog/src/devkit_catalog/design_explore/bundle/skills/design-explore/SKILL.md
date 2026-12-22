---
name: design-explore
description: "Explores distinct solution directions and their tradeoffs for an architecture, data model, module boundary, processing workflow or development workflow. Use only when the user explicitly invokes design-explore."
---

# General solution exploration

Run only when the user explicitly invokes this entry.
Help choose a useful way to solve the supplied design problem while preserving its actual goal and hard constraints.

## Boundaries

- Explore solution directions; implementation starts only through a separate request and the existing project workflow.
- Return in conversation by default; only the coordinator writes an explicitly requested destination under project rules.
- Delegated roles inspect assigned sources and return proposals or evidence; they write no product source or retained artifacts.
- Keep current settings and authority; invocation grants no commit, delivery approval or publication permission.
- Follow tool and access restrictions; stop a denied operation without another route around the refusal.
- Keep roles optional and local; role instructions provide no native permission or filesystem isolation.
- Require no fixed cast, option count, numeric score, consensus, research report, prototype or comparative-effectiveness experiment.

## Procedure

1. Recover the problem, intended benefit, existing design, hard constraints and open preferences from context; ask
   only for missing facts that change useful directions. A proposed solution is a starting point unless the user
   fixes it as a hard constraint.
2. Choose useful premises. Read `references/exploration-methods.md` when choosing or developing alternative
   mechanisms for an architecture, model, module boundary or workflow.
3. Keep a question inline when the supplied context answers it. Delegate only an independent premise, evidence
   question or critique that can change the useful directions.
   Read `references/orchestration.md` before delegating.
4. Compare actual returned mechanisms on complexity removed or added, responsibility, coupling, failure behavior and
   adoption cost; distinguish inspected evidence from inference and unknowns. Product brands, renamed components or
   role labels are not materially different mechanisms.
5. Preserve an unconventional plausible mechanism and its benefit instead of averaging candidates into a generic
   feature list. Criticize a candidate only where it can change a consequential choice, normally in one
   critique/refinement pass; zero findings is valid.
6. Return useful directions with their distinguishing mechanism, benefit, main tradeoff and decision-changing
   assumption; add an illustrative sketch, data shape, sequence or example when it explains the mechanism.
   Recommend a direction when justified and name any unresolved choice. Suggest a next check only for a concrete
   unknown that changes that choice.
7. If a destination is requested, preserve its format and writing authority; if unavailable or refused, keep the
   conversation result and name the blocked write. Create no document or delivery unit by default.

## Completion

- Each returned direction states its mechanism, benefit, main tradeoff and decision-changing assumption, and the
  result either recommends a direction or names the unresolved choice.
- The report states missing returns, uninspected evidence and context limitations without claiming creative superiority.
- A requested destination contains only the authorized result, or the report names why that write remains blocked.
- No implementation, settings change, commit, approval or publication follows from exploration alone.
