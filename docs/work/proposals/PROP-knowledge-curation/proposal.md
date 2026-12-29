---
id: PROP-knowledge-curation
title: Collect and apply external knowledge during development
summary: "Guide agents to reuse and refresh sourced knowledge while preserving the boundary between external evidence and project decisions."
status: reviewing
created_at: 2026-12-28
target_area: behavior/capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
depends_on: [SPEC-knowledge-retrieval]
boundaries:
  owns:
    - docs/behavior/capabilities/delivery/
    - docs/behavior/capabilities/harness/
    - docs/behavior/capabilities/documents/
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
    - packages/devkit-development/tests/integration/bundles/
    - packages/devkit-development/tests/support/spec_support/
    - packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py
    - packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/
    - packages/devkit-docs/tests/integration/bundles/docs/
  excludes:
    - packages/devkit-dist/src/devkit_dist/features/search/
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-knowledge-curation] Collect and apply external knowledge during development

**Purpose.** Coding agents should actively find and use external terminology, methods and patterns when a task calls for them.
They should turn useful research into knowledge another agent can find from a differently worded question.
Assumed: Reuse fails if the next agent cannot tell which behavior a source demonstrates and which choices belong to the project.

## 1. Background & Hypothesis

`SPEC-knowledge-retrieval` is complete. `UC-find-the-right-documents` extension 1i can already
take an agent from a symptom to one glossary entry. A research report can survive as a material
under `CAP-DLV-deep-research` §1. Neither helps an agent that never thinks to look for the explanation.

Both approaches use `CAP-HARN-agent-guidance#reference-first` when a method is uncertain.
A short cue at that decision point should make relevant sources easier to reuse without requiring
a catalog read on every task. See the [retrieval checks and options](materials/curation.md).

## 2. Technical Spike Questions

**What starts the lookup?** An unresolved external question about a term, symptom, method or pattern.
Reuse what the brief already establishes. Go directly to local evidence for a local question.

**Where do agents learn the procedure?** Ship `knowledge-usage` and `knowledge-writing` on demand in
`docs:core`. The first serves readers, including agents with no write authority. The second serves
authors. Keep one short cue in docs context. Use the same instructions for an authorized request
to organize materials or refresh a topic. A standalone `/knowledge` entry would duplicate this route.
The optional research entry keeps its own explicit invocation and retained report.

**What can be refreshed?** Only the claim for which the agent verified a changed source or limit.
Retain each version's conditions and evidence. An unchecked version remains an open question.
A contributor without the necessary paths passes the claim, proposed destination and evidence
back to the caller for a later authorized change.

## 3. Proposed Design & Impact

### Planning decisions

1. **Reach both approaches.** Point from development's shared method guidance to the docs instruction
   when a reusable external explanation could help. Include unfamiliar terminology and symptoms
   in the common cue so an agent can recognize them before choosing a method. Keep the existing
   method and Steering triggers. Give the SDD Scout the instruction pointer only under its existing
   external evidence assignment. Put the search commands in the docs instruction.
   An early decision Scout still traces project owners only.
2. **Separate the questions.** For settled choices, follow entry and owner metadata, references,
   original clauses and consumer exceptions under `ADR-direct-scout-discovery` §4 and
   `CAP-HARN-agent-guidance#supplementary-search`. Never use keywords or embeddings for that lookup,
   including retries. A missing link calls for scoped metadata traversal and an explicit gap if
   incomplete. When a task also has an external question, search just for that observation.
   A plausible example grants no project authority.
3. **Find a sense.** In the permitted namespace, preserve the symptom locally alongside a neutral English
   rewrite. Let the CLI expand terms and bound the combined results. Compare senses before narrowing
   by topic. For example, character placement and a machine hinge can both be called *pivot*.
   The example leaves the cause open.

   ```sh
   uv run devkit docs search "여백을 자르면 발이 흔들린다" \
     --query "character feet shift after trimming transparent sprite margins" \
     --kind knowledge --limit 5 --explain
   uv run devkit docs terms pivot
   uv run devkit docs terms pivot --topic animation
   ```

4. **Verify before applying.** Use the returned address, including its exact entry key.
   Open it with `docs show`. A matching line can be a summary. Read the claim and its evidence row.
   Resolve a material with `docs resolve` and open the returned file at the cited passage.
   Before citing retained research, verify the passage in the committed version available to the
   consumer. A local-only report or edit is a candidate. Return it to the caller without citing it
   or committing it on the author's behalf.
   For a URL, check the cited section within access and disclosure limits.
   Compare the revision or date, assumptions and exceptions with the task.
   Cite the supported observation, local prediction and limits separately from the project clause
   governing adoption. An offset for unrotated frames with a top-left origin needs another check
   before use with a rotated frame.
5. **Handle gaps.** Distinguish an empty result from an error, skipped source or ambiguous identity.
   For missing, stale or conflicting evidence, identify the disputed claim. Where authorized, check
   an applicable source using only public terms outside the project. Prefer the primary passage for
   disputed behavior while retaining other reliable evidence. Otherwise report the gap and continue
   independent work. Stop once the choice is settled. Keep tests and requested experiments.
6. **Keep one explanation.** For an authorized reusable finding, compare existing topics, spellings,
   situations and addresses before writing. Cite existing material IDs and leave one-off observations
   and original reports in place. Update the matching sense in place. Use a topic glossary entry
   for a short definition or a typed page when the explanation needs examples or limits.
   Preserve distinct senses and attach evidence to each claim or group.
   Keep the entry key through a display edit. Promote an entry only with authority to move its evidence
   and repair all current citations together. Leave historical citations intact.
7. **Verify reuse.** Run document checks and repeat the lookup with another formulation.
   Follow the result back to the revised passage. If retrieval misses it, review the situations and
   spellings for that sense. Report any remaining gap. Create no index.

In SDD Planning, keep useful findings in the proposal within its allowed paths. Cite committed research
materials by ID without copying them. For an out-of-scope correction, include the address, claim,
change, version limits and passage in the return to the caller. Development uses its authorized work
record and paths. Adaptive uses the result in the current iteration under existing Host discretion.
No suggestion creates a task, grants write access or requires a new record.

## Non-Goals

- **Scope Excluded**: Changing project authority, granting research or write access, or starting or suggesting
  the explicit research entry automatically.
- **Scope Excluded**: Requiring searches on unrelated edits, converting the materials archive in bulk,
  implementing retrieval commands or defining the document schema.
- **Scope Excluded**: Adding a skill, dependency edge, workflow gate or mandatory Adaptive record.

## 4. Lifecycle & Retirement Criteria

Verify the installed guidance in both approaches and with docs alone. Run the cases below against
local fixtures with known sources. Check guidance reachability and CLI behavior mechanically.
Review the agent's conclusions separately. A ranked hit alone cannot demonstrate understanding.
Recheck affected context verification mappings on the combined tree as described in `PROP-knowledge-curation-target`.
If an example becomes policy or a source loses its limits, revise the guidance before adoption.
Removing the cues and instructions leaves all original and curated documents usable.

## Acceptance Criteria

### [AC-01] Find a term from an unfamiliar symptom

Given the sprite report in §3, a trim-offset explanation and two meanings of *pivot*, when an SDD
planner or an Adaptive agent investigates the movement without invoking a skill, then the installed
cue reaches the same usage instruction. Replay its example with both meanings in the permitted
scope. Require the original query and rewrite. Repeat the unchanged query and check the same
ordered set of at most five distinct addresses including the trim explanation.
Before filtering, require two pivot addresses. Open both meanings. Distinguish the machine rotation center
from the character placement origin. Explain why placement fits the sprite and confirm the
animation filter selects that entry.
Follow the address to its evidence and check the coordinate assumptions. A rotated frame remains
unverified without matching evidence. A spelling-only edit requires no search or catalog read.

Before editing, read `global/intent/adaptive-evidence` Priority and Left open and
`CAP-HARN-agent-guidance#reference-first`. The owner accepts time to assess relevant sources.
Keep source and method choice open. Check a settled brief, a local-only question and missing access.
Expect no redundant search, no leaked private detail and no loss of requested tests or experiments.

### [AC-02] Separate observations from project decisions

Given a source demonstrating linked tooltips, when the same link occurs twice, then the agent identifies
which occurrence receives focus on return as a separate question. Read `ADR-direct-scout-discovery` §4
and `CAP-HARN-agent-guidance#supplementary-search` before editing. Replay owner lookup and a missing
link with and without a model. Verify no search or model call for the decision, even on retry.
Accept paging through metadata when necessary. A confirmed missing rule leaves the choice open.
An unchecked owner remains a named gap. Neither result grants authority.

Check the installed Scout with a decision-only brief and a separate external evidence assignment.
Only the latter reaches Knowledge usage within its read scope. Under
`CAP-DLV-deep-research#no-suggestion`, neither route offers or starts the explicit research entry.
Verify the SDD caller still checks decisive clauses and Adaptive retains its choice of method.

### [AC-03] Reuse a correction in a fresh task

Given two conflicting source versions and a second unaffected claim, when an authorized agent corrects
the applicable explanation, then a second agent finds the revision under different wording and verifies
both version boundaries from committed inputs alone. Verify the cited passage in the committed
material, including any supporting file it needs. Repeat with an uncommitted report and with
only the cited passage changed locally. Both return a candidate without adding a citation or
committing the report. Before editing, read `CAP-DLV-deep-research#research-completion`,
`global/intent/documents-in-development` Priority and
`ADR-knowledge-entry-references` §§4–5. Compare the raw material, unrelated evidence,
canonical addresses, current incoming references and files before and after. Expect one explanation
per sense and no index file. Verify a display edit preserves the key. Promotion pays the cost of
repairing current citations in the same change. Check both short and standalone forms.

With read-only scope or incomplete repair authority, require an unchanged tree and the sourced
candidate returned to the caller. Check that Planning confines any record to its proposal and that
Adaptive needs no SDD records. If one version is inaccessible, retain verified limits and identify
the missing passage without inventing a correction.
