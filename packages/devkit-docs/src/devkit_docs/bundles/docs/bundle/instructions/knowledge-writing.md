---
name: knowledge-writing
description: Read before organizing materials or curating Knowledge on request or in an explicitly enabled workflow. Covers evidence, placement, authority, correction and verification.
---

# Keep one explanation per sense

For internal or external findings, save raw evidence in Materials within scope without judging necessity or reuse.
For a team benchmark, keep the raw run there even when no explanation follows.

1. Start curation only on explicit user request or when the workflow explicitly enables automatic curation.
   Otherwise stop here without Knowledge edits or unsolicited candidates, even with write access or a verified correction.
   Keep lookup read-only and honor disabled learning. Never start a retrospective from these criteria.
   Follow the caller's timing, topic for new entries and approval process.
   Assess findings you can explain independently of the task, including new support or a changed limit.
   Require no prediction of future reuse.
   Skip mere lookup, a routine pass, raw logs, repeats and unverified inference.
2. Before writing, use `knowledge-usage` to search variants with `devkit docs search` and `devkit docs terms`.
   Check the topic and sense across permitted topics and namespaces with `uv run devkit docs knowledge`.
   Use `--all-namespaces` only when all are permitted.
   Open plausible matches with `uv run devkit docs show '<address>'` before choosing a destination.
   Check incoming citations with `uv run devkit docs refs '<address>' --direction in` through the last page.
3. For internal or external findings, verify each claim against a passage or result accessible to readers.
   Record its revision, conditions and limits. Distinguish observations from inferences and demonstrated causes.
   Cite a definition or requirement directly. A clause alone gives no evidence that compliance reduces defects.
   Treat a successful run as evidence of feasibility under the tested conditions. Improvement needs a comparison.
   For a benefit, harm or comparative advantage, explain beside the claim how strongly the evidence supports it and why.
   Name the conditions, the alternative actually tested and the observed outcomes, including known costs and harms.
   Say when a comparison is missing. Distinguish an unmeasured outcome from a measured one showing no difference.
   For contrary results, give each trial's evidence and limits and identify the unresolved disagreement.
   Even for one passage, group claims only when their support and limits match.
   For a local trial, cite the retained material by ID and passage, including the check and observed result.
   Conversation alone cannot support an evidence row.
   Keep project adoption decisions with their owners.
   Check authority for the complete edit, including citation repairs, before saving anything.
   If access or write scope falls short, lookup is incomplete or evidence is missing, leave the tree unchanged.
   In that case return an unsaved candidate with the proposed change, destination, source passage, version limits and gaps
   within disclosure limits. Never duplicate a blocked finding elsewhere.
4. Skip repeated evidence. Within the request or authorized workflow step, automatically save and report verified nonconflicting additions
   and simple supplements without separate approval.
   A simple supplement adds evidence or a separately verified case while retaining every claim, limit and action.
   Hold conflicts, changed judgments and procedure changes for authorized resolution before editing.
   Recheck current sources and permissions before applying a decision. Preserve unrelated edits.
   Update a matching sense in place even in another topic. Link related entries.
   Preserve the entry key through display edits.
   Keep distinct senses separate.
   Only for a new sense, use the caller's topic or the topic that fits the requested finding.
   For a short definition use `.devkit/managed/docs/templates/knowledge-glossary.md`.
   For examples or detailed limits choose concept, method, pattern, standard or case using
   `.devkit/managed/docs/templates/knowledge.md`.
   Retain useful earlier spellings in `Terms:` on an entry or `terms` on a page.
   Reserve `aliases` for document identity.
   On promotion move the explanation and evidence and repair all current citations together.
   Leave historical citations intact.
5. For an authorized correction, change only the verified claim.
   Preserve unrelated claims and attach evidence to each claim or group.
   Keep each applicable version's conditions separate.
   If a version is inaccessible, retain verified limits and identify the missing passage without inferring a correction.
   For example, a change of units can require two rows.

   ```markdown
   Evidence: `MAT-example` | Placement | 1 | 2026-12-28 | Unrotated frames, pixels
   Evidence: https://example.org/atlas#placement | Placement | 2 | 2026-12-28 | Unrotated frames, normalized coordinates
   ```

6. Run `uv run devkit rules check` and repair any findings within scope until it passes.
   Repeat the lookup with different wording. Follow the hit to the revised passage and evidence.
   Separately run `uv run devkit docs resolve '<address>'` and `uv run devkit docs show '<address>'`
   on the exact page ID or glossary address including `#<key>`. A parent hit cannot verify an entry.
   Repeat the incoming reference check through the last page and verify affected citations.
   Zero incoming references are valid for a new finding.
   On a miss, review the sense's situations and spellings and retry within scope.
   Report changes and any remaining gap without creating an index.
