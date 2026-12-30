---
name: kit-knowledge
description: >-
  Create or update Knowledge from current conversation experience or user-designated Materials.
  Use only when the user explicitly invokes $kit-knowledge or /kit-knowledge.
---

# Curate Knowledge on request

Run only when the user explicitly invokes this skill.
Treat invocation as a curation request for this task. It grants no extra access, disclosure or write authority.
Keep the repository's workflow and approval boundaries even when the skill is installed globally.

1. Use the Materials the user designates or, by default, experience from the current conversation.
   Limit the work to any named focus. Treat conversation as a lead, never as a citation.
   For example, for `/kit-knowledge explain the benchmark slowdown`, find the measured result and its conditions.
2. If devkit docs is available in the project, run `uv run devkit get-context docs`.
   If the docs package or guidance is missing, report the missing support and leave Knowledge unchanged.
3. Follow `knowledge-usage` and `knowledge-writing` to check sources, find the matching sense
   and create, supplement or correct the entry within scope.
   Where permitted, retain a verified local result in Materials with its revision, conditions and check.
   Keep transcripts and private inputs out of the entry.
4. Report the changed addresses and verification results.
   For blocked items, return the permitted candidate details and what would close the gap.
