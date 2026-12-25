---
id: CAP-DLV-design-exploration
title: General solution exploration
summary: "An opt-in user-invoked skill explores design mechanisms through optional local roles and a bounded author-response exchange, returning evidence-aware directions without implementation authority."
area: delivery
status: active
entrypoints:
  - bundles/devkit-catalog/src/devkit_catalog/design_explore/bundle/skills/design-explore/SKILL.md
created_at: 2026-11-05
usecases:
  - UC-explore-a-design-problem
---

# [CAP-DLV-design-exploration] General solution exploration

## 1. Summary

The design-explore catalog bundle helps choose useful mechanisms for architecture, data models, module boundaries
and processing or development workflows. `ADR-explicit-solution-exploration` records its independent entry,
skill-local roles and output authority. `ADR-optional-design-critique-response` records the optional response
within the existing critique/refinement pass.

## 2. Scope and Boundary

- **In-Scope**: bounded problem framing, distinct mechanisms, optional premise exploration, relevant references,
  consequential criticism, optional author responses and synthesis of useful directions with tradeoffs.
- **Out-of-Scope**: runtime projection (`CAP-DIST-agent-projections`), implementation and delivery authority
  (the consumer's workflow), sourced research investigations (`CAP-DLV-deep-research`) and interface improvement
  (`CAP-DLV-uiux-improvement`).
- **Scope Excluded**: mandatory documents, business brainstorming, global specialists, persistent memory,
  automatic companion invocation, fixed casts or counts, scoring, consensus and comparative-benefit experiments.

## 3. Business Rules and Policies

1. **Opt-in entry**: WHERE design-explore:core is selected, sync MUST deploy one user-only skill, three local roles
   and two references without global specialist registration or ambient design guidance.
   Test: `bundles/devkit-catalog/tests/integration/bundles/test_design_explore.py`.
2. **Explicit invocation**: The skill MUST run only on explicit user invocation.
   Review: the entry guard and user-only projection integration test.
3. **Local assignments**: WHEN delegating, the coordinator MUST pass a selected role's absolute path resolved from
   the invoked skill, with goal, premise, relevant facts, constraints, permitted actions, read/write boundaries,
   stop condition and expected return, to a `role-worker` subagent, or to the host's general subagent
   (`general-purpose` on Claude Code) for an assignment that interacts with a running UI. IF `role-worker` is
   unavailable, THEN the coordinator MUST stop that delegation and report the missing subagent and its cause
   (`ADR-role-worker-subagent`, `ADR-essential-delegation-package`).
   Review: `test_optional_local_assignments_and_evidence_boundaries`.
4. **Independent first passes**: WHERE fresh children without parent inheritance are supported, the coordinator
   SHOULD withhold peer conclusions from their first-pass assignments.
   Review: `test_optional_local_assignments_and_evidence_boundaries`.
5. **Honest fallback**: IF fresh children or role returns are unavailable, THEN the coordinator MUST disclose
   shared-context passes or missing coverage, including an unavailable author response, without inventing
   independence, an author reply or agreement; inline analysis is labeled as the coordinator's own.
   Review: `test_optional_local_assignments_and_evidence_boundaries`.
6. **Output authority**: WHEN exploration finishes, the coordinator MUST return in conversation unless a destination
   is explicitly requested. Review: `test_general_design_and_output_authority_contracts`.
7. **Retention owner**: WHERE a destination is explicitly requested, only the coordinator MUST write it under the
   consumer's existing format, permissions and project rules. Review: entry procedure and local role boundaries.
8. **Role authority**: WHEN a role runs, it MUST leave product source, retained files, settings, index and HEAD
   unchanged. Review: `test_optional_local_assignments_and_evidence_boundaries`.
9. **Exploration boundary**: The invocation MUST confer no automatic implementation, settings change, commit,
   delivery approval or publication authority. Review: `test_general_design_and_output_authority_contracts`.
10. **Preserved goal**: WHEN exploring mechanisms, the coordinator SHOULD preserve the actual goal and hard
    constraints while questioning proposed means and open preferences.
    Review only: entry procedure, exploration examples and semantic review.
11. **Useful distinction**: WHEN presenting directions, the coordinator SHOULD explain mechanisms, benefits,
    tradeoffs and decision-changing assumptions rather than count brands, names or role labels as design diversity.
    Review: `test_general_design_and_output_authority_contracts`.
12. **Optional support**: WHEN selecting useful work, the coordinator MAY keep it inline or use local explorers,
    researcher and critic without a cast, count, score, survey, prototype, consensus or benefit-proof prerequisite.
    Review: entry, researcher and critic instructions.
13. **Preserved differences**: WHEN synthesizing, the coordinator SHOULD retain plausible unconventional mechanisms
    and their benefits instead of averaging candidates into a generic feature list.
    Review: `test_general_design_and_output_authority_contracts`.
14. **Bounded uncertainty**: WHEN reporting evidence or critique, the coordinator SHOULD separate inspected support,
    inference and unknowns, permit zero criticism findings and normally use one useful refinement pass.
    Review: local researcher/critic instructions and semantic review of `SPEC-design-explore-counterarguments`.
15. **Refused operation**: IF access or a requested destination is refused, THEN the coordinator MUST stop that
    operation without bypassing the refusal and name the blocked work alongside the useful result.
    Review: entry procedure and local role boundaries.
16. **Independent lifecycle**: WHEN the bundle is removed or reselected, sync MUST preserve user artifacts and other
    selected bundles. Test: integration removal check and
    `bundles/devkit-catalog/tests/e2e/bundles/design_explore/test_installed_consumer.py`.

17. **Optional response exchange**: WHEN a supported objection can change feasibility, a consequential tradeoff or
    the recommendation against the goal or hard constraints, the coordinator SHOULD use one critic pass and at
    most one author response per affected candidate within the existing optional refinement pass.
    Review: `test_optional_author_response_has_evidence_disposition_and_stop_contracts` and semantic review.
18. **Response assignment**: WHEN selecting an objection for response after independent initial passes, the
    coordinator SHOULD supply the original explorer with the actual candidate, objection, evidence, failure
    condition, affected choice and preserved constraints.
    Review: the orchestration and solution-explorer instructions and the response-contract test.
19. **Response handling**: WHEN answering a selected objection, the explorer SHOULD accept and revise, rebut with
    inspected support or labeled inference, or identify a bounded unknown without presenting uninspected claims
    or inaccessible support as proof of refutation.
    Review: the response-contract test and semantic review of accept/revise, rebuttal and unknown examples.
20. **Objection disposition**: WHEN synthesizing a response exchange, the coordinator SHOULD report the actual
    response/revision and its reasoned disposition per selected objection with remaining decision-changing uncertainty.
    Review: the response-contract test and installed-consumer coverage; no schema or retained document is required.
21. **Further-pass bound**: WHEN a further pass could change the recommendation, the coordinator SHOULD name the
    concrete unresolved question and finite pass/time bound before starting it, otherwise return the unresolved
    assumption after the normal exchange without an automatic critic reply or implementation.
    Review: the response-contract test and semantic unresolved-disagreement example.

Checks establish instruction and packaging consistency. They do not measure model obedience, creativity or team
superiority. Fresh context and Markdown role boundaries provide no native filesystem or permission isolation.

## 4. Interfaces and Data Contracts

The coordinator uses `council.md` to compare independent proposals
under `.devkit/managed/essential/orchestration/`. For an open choice it consults the stance in
`CAP-DIST-essential-bundle`. Local role and effort limits apply to either route.

Select `uv run devkit add design-explore` or design-explore:core, then explicitly invoke `/design-explore <problem>`.
Registration is `design-explore = "devkit_catalog.design_explore"`. Dist and catalog suffice without agt, docs or
spec packages: local assignments need the `essential` bundle's `role-worker` subagent, and devkit-catalog brings
devkit-essential with an exact pin. Selection starts no work and changes no development approach.

The skill routes conditional reads to `references/exploration-methods.md` and `references/orchestration.md`.
Local role files are solution-explorer, reference-researcher and design-critic; only selected bodies are loaded.
Explorers return a premise, concrete mechanism/example, benefit, tradeoff, evidence/inference and unknowns.
Researchers return supported findings with sources, transfer limits and gaps. Critics return supported findings
with evidence, failure conditions and the smallest useful refinement; zero findings is valid.
A critic receives the actual candidate under a neutral label. The read boundary includes the role file.
After independent first passes, only the original explorer with matching candidate, sources and constraints
can continue a bounded author response. Recheck changed evidence and disclose missing coverage.
A resolved exchange returns to the requested output without inventing an unresolved question.
The explorer returns an actual
acceptance/revision, evidence-qualified rebuttal or bounded unknown for each selected objection. The coordinator
judges each response against preserved constraints and discloses absent returns or inline fallback.
Only actual returns inform synthesis. No result schema, fixed option count or retained document kind is required.
