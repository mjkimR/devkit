---
name: knowledge-usage
description: Read before looking up a term, symptom, method or pattern in Knowledge or applying a finding. Explains how to distinguish senses and check sources.
---

# Check an internal or external finding

1. Separate the observation from any question about project choices.
   For project choices follow entry and owner metadata, references, original clauses and consumer exceptions.
   Even on retry, use no keyword or embedding search for those choices.
   For a gap, page through permitted metadata and name any unchecked owner.
   A verified absence leaves the choice open.
   For example, linked tooltips can work in a demonstration.
   Which occurrence regains focus when the same link appears twice is a separate project question.
2. If the brief settles the question, reuse its evidence.
   For a direct check of current state, such as the installed version, go directly to local evidence.
   For a known Knowledge address, go straight to `uv run devkit docs show '<address>'` and check its sources.
   For an unresolved reusable finding, search Knowledge first, before `rg`, grep or listing files.
   A repository-only assignment still starts here for prior observations or experiments within scope.
   For example, to explain a repeated failure from earlier trials, search for the symptom before scanning logs.
   Use only queries whose inputs and search scope your assignment permits. Keep private details local.
   Even for an English report, start with a neutral English rewrite.
   Add a distinct English alternative with `--query`. Use different terms or a different perspective on the same question.
   Omit the original report by default.
   Only when exact wording helps and disclosure is permitted, append the relevant original fragment as another `--query`.
   For example, use an exact error, a proper name or a registered local term such as `--query "발 고정점"`.
   The CLI deduplicates queries and expands terms.
   Compare up to five explained hits. If a spelling needs clarification, check its senses with `docs terms`.

   ```sh
   uv run devkit docs search "character feet shift after trimming transparent sprite margins" \
     --query "how to keep animation frames aligned when cropping sprites" \
     --kind knowledge --limit 5 --explain
   uv run devkit docs terms pivot
   ```

3. Before narrowing by topic, open each accessible meaning with `uv run devkit docs show '<address>'`.
   Keep the exact entry key, for example `KN-animation#pivot`.
   Compare the character placement origin with the rotation center of a machine.
   The report concerns frame placement, so check `uv run devkit docs terms pivot --topic animation`.
   Use the matching address to read the claim and its evidence rows even if the hit shows a summary.
4. For internal and external findings, check the cited passage within your read permissions.
   For Materials, take the cited IDs from the claim's evidence rows.
   Resolve them together with the exact page or entry address, including any key.
   Run `uv run devkit docs resolve '<address>' MAT-example`, appending other cited IDs to the same call.
   The Knowledge address prevents index, catalog, vector and parse memo writes even on errors.
   Resolving a Material alone can create or update the ordinary transient parse memo.
   Resolution gives locations only. Verify the citation against the row and read the cited passage.
   Check publication requirements separately from local resolution.
   For retained research, use `git show HEAD:<repository-relative-path>` at the consumer revision
   for the report and each supporting file the claim needs.
   If a report, passage or dependency exists only locally, report the gap without citing or committing it.
   For a URL, open the cited section within access and disclosure limits.
   Compare each source's date or revision, assumptions and exceptions with the task.
   An offset from a top-left origin for unrotated sprites leaves rotated frames unverified.
5. Distinguish an empty selection from an unavailable command, failed lookup, skipped source or duplicate key.
   If the search is empty, try a different English description when another wording could help.
   If lookup is unavailable or still empty, report the gap and continue with permitted independent work.
   For missing, stale or conflicting evidence, name the disputed claim and the remaining gap.
   If authorized, check the applicable primary passage and retain other reliable evidence.
   Use only public terms outside the project.
   If access fails, report what remains unchecked and continue independent work.
6. Before recommending a method from a finding, identify the intended outcome, fixed constraints and available alternative.
   If the goal is unknown, leave applicability open.
   Compare the choice with the source's population or workload, duration, baseline, measures and costs where relevant.
   Even for an older entry, report a missing comparison if the passage leaves it open.
   In the task response, explain which results transfer and why.
   Separate observations from local predictions and name any unchecked assumptions.
   If a gap could change the recommendation, name the smallest comparison that would address it.
   Naming a comparison grants no permission to run it. Leave adoption to the project owner.

   Suppose parallel agents finish independent tasks faster than one agent.
   If delegation is required and a long task must retain earlier decisions, speed alone cannot settle assignment size.
   A useful comparison keeps the task fixed and contrasts fewer large assignments with more small ones,
   measuring decisions lost at handoffs and context duplicated across agents.

7. Stop when the evidence settles the question.
   Keep lookup read-only even when you verify a correction and have write access.
   Leave the entry unchanged and offer no curation candidate during ordinary reuse.
   Only for requested or explicitly enabled curation, follow `knowledge-writing`.
   Cite the supported observation and limits and identify any project authority separately.
   Keep requested experiments and tests.
