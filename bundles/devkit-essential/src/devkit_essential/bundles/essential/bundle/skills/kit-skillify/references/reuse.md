# Use evidence

## Lookup

1. Before a context-dependent choice, use the Knowledge criteria below even for unlinked findings.
   Pass only the question and read permissions. Keep observations in conversation until work and checks finish.
   Even with write access, save nothing during Lookup.
   Follow relevant links on demand. Check the version, local conditions and exceptions before applying a finding.
2. Use evidence only for choices left open by the procedure and project commitments.
   Even if evidence suggests a required reset is redundant, reset and run the prescribed comparison.
3. If lookup fails or support is absent, continue independent work and all mandatory checks.
   Report the gap and the missing access or setup. Never infer novelty from a failed lookup.

## Knowledge criteria

1. If docs support is missing, explain the missing docs package or core preset.
   Leave findings unsaved and continue independent work.
2. Run `uv run devkit get-context docs` and follow `knowledge-usage` across permitted topics and namespaces.
   For read-only lookup stop here, even when the environment permits writes.
   Only when this skill calls for curation or the user requests Knowledge maintenance, follow `knowledge-writing`
   for eligibility, evidence, placement, write authority and verification.
   Pass the actual permissions and the destination for new findings.
   Return unsaved candidates and gaps to the caller. Bring conflicts and changed judgments to Changes.

## Changes

After any work and checks, handle requested maintenance here. Never ask for a learning choice on use.
Treat evidence labels as procedure changes. Preserve step evidence when switching learning.

Before proposing a safeguard, check whether removing obsolete steps or combining redundant ones
would address the risk while retaining mandatory checks.
Propose a safeguard only for a remaining risk.

1. If proposals remain, present conflicts, changed judgments and all proposed behavior changes, including simplifications,
   in one decision batch. For each item show before and after, evidence, supported cases and dependencies.
   Identify independent choices. Ask which items to apply.
2. Recheck the affected sources and permissions before writing.
   Apply only specifically approved, still-current items with all dependencies approved and applicable.
   If a prerequisite fails, skip the changes that require it.
   Leave declined, deferred, stale and dependent changes unapplied. Explain skips without another round.
   Never carry a pending decision forward or use a finding as approval on a later run.
3. In this session edit only owning sources, never managed files or projections. Preserve unrelated edits and the main result.
   Verify changed findings by the Knowledge criteria.
   For skill edits, preserve activation and check the source and intended preset with `uv run devkit bundle validate <source>` and
   `uv run devkit bundle plan <source> --preset <preset>`.
   For an unselected source, report the live projection gap and run the remaining checks only in an authorized isolated fixture.
   If that fixture is unavailable, skip those checks and report the gap.
   Run `uv run devkit sync` then `uv run devkit sync --check`.
   Compare the receipt and actual host copy with the intended change.
   Check relative links and verify fresh use without the creator or prior conversation.
   Exercise required checks and an unaffected case on an authorized safe fixture.
   If only loading is safe, report just that and name the unverified checks.
4. Report saved changes and distribution checks separately from step evidence and unsaved or unverified results.
   A fixture cannot verify untried real work.
   Name what would unblock each gap. If sync fails, preserve the source and report the projection unverified.
   Before retrying, inspect current sources again.

## Review

1. After the work and checks, review the outcome once in this session.
   Skip review if no actual work ran.
   Only now apply the Knowledge criteria to new or changed findings with the actual write permissions.
   Keep unverified steps and assumptions out of Knowledge.
   Place only novel experience in the shared
   `skill-learning` topic under `docs/reference/knowledge/` at the project root.
   A failed check is no evidence of success.
2. Look for simplifications and apply the safeguard check under Changes above.
   Do not reopen a proposal on repeated evidence alone.
   If nothing improved and no gap remains, finish without learning commentary, edits or questions.
3. Combine overlapping reviews and requested edits under Changes above.
