---
name: knowledge-writing
description: Read before curating reusable internal or external findings, organizing materials or correcting Knowledge. Covers placement by sense, version limits, promotion and verification.
---

# Keep one explanation per sense

1. Save raw material without judging necessity or reuse.
   When curating internal or external findings, verify each claim against its source and limits.
   For a team benchmark, retain the raw run in Materials and cite its measured result with the workload and revision.
   Keep project adoption decisions with their owners.
   Use `knowledge-usage` to check the source passage and compare existing situations, spellings and addresses.
   Browse `uv run devkit docs knowledge` in the permitted namespace and check the topic and sense.
   Leave raw reports and one-off observations in place.
   Cite an existing material by ID once its passage is ready for citation.
2. Before moving a claim, inspect `uv run devkit docs refs '<address>' --direction in` through the last page.
   Check authority for the complete edit, including current citation repairs.
   If access or write scope falls short, leave the tree unchanged.
   Return the claim, proposed change and destination, source passage, version limits and gaps to the caller.
3. Update a matching sense in place.
   For a short definition use `.devkit/managed/docs/templates/knowledge-glossary.md`.
   Keep distinct senses separate and preserve the entry key through display edits.
   For examples or detailed limits choose concept, method, pattern, standard or case using
   `.devkit/managed/docs/templates/knowledge.md`.
   Retain useful earlier spellings in `Terms:` on an entry or `terms` on a page.
   Reserve `aliases` for document identity.
   On promotion move the explanation and evidence and repair all current citations together.
   Leave historical citations intact.
4. When a source changes, correct only the verified claim.
   Preserve unrelated claims and attach evidence to each claim or group.
   Keep each applicable version's conditions separate.
   If a version is inaccessible, retain verified limits and identify the missing passage without inferring a correction.
   For example, a change of units can require two rows.

   ```markdown
   Evidence: `MAT-example` | Placement | 1 | 2026-12-28 | Unrotated frames, pixels
   Evidence: https://example.org/atlas#placement | Placement | 2 | 2026-12-28 | Unrotated frames, normalized coordinates
   ```

5. Run `uv run devkit rules check` and repair any findings within scope until it passes.
   Recheck incoming references and repeat the lookup with different wording.
   Follow the returned address back to the revised passage.
   On a miss, review the sense's situations and spellings and retry.
   Report any remaining gap without creating an index.
