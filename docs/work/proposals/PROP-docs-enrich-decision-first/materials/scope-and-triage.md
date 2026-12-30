# Scope and triage evidence for `PROP-docs-enrich-decision-first`

Checked the working tree at `47c64342e89fdc02a6b709b824e80bf5a69bb100`.
These observations describe the shipped text. No measurements of user response time or model behavior were taken.

## Entry and authority

- Under `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/`,
  `kit-docs-enrich/SKILL.md:10–37` limits evidence, defaults to one path and checks the reader's actual lookup.
  Its conditional `references/devkit.md` follows owners, filters and sources across packages.
  A rigid directory allowlist would lose evidence, especially when a decision cites another owner.
- The same skill at lines 41–75 checks attribution, competing explanations and cheaper corrections.
  Lines 77–85 show the seven details and lines 87–98 check authorization, current evidence and reader retrieval.
  `kit-decision-brief/SKILL.md:10–12` focuses attention on pending choices but does not perform this documentation review.
- `CAP-DIST-essential-bundle#documentation-review-entry` and `CAP-DIST-essential-bundle#useful-changes`
  are at lines 433–435 and 444–445. The interface starts at line 517.
  The essential README at lines 186–197 repeats the default and numbered selection.
  `test_explicit_skills.py:136–187` checks conditional use, dependencies and invocation.
  The rule lookup found no linked contract tests for the two rules being replaced.
- The Scout's grant and attribution checks agree with `CAP-DIST-essential-bundle#edit-authority`,
  `ADR-intent-sources` §4 and `CAP-DOCS-docs-bundle#knowledge-cue`.
  Knowledge lookup alone permits no unsolicited curation candidate or edit.
  A user asking for a Knowledge review can still learn that evidence is incomplete.
  Curation requires the applicable explicit trigger and authority covering the change.
- The essential owner adopts `global/intent/essential-skill-invocation` and `global/intent/docs-knowledge`
  across modes. The explicit orchestration rules apply to their own invocation.
  Skill learning and maintenance sweep rules govern separate activities.
  `ADR-delegated-work-control` §4 leaves presentation open, and `ADR-reconcile-settled-intent` §4 preserves write limits.
  The scan covered distribution choices, Intent summaries including area-free records and incoming replacements.
  No other approval step follows from these clauses.

## Planning comparison

| Option considered by Planning | Cost and benefit | Disposition |
| --- | --- | --- |
| Keep current behavior | No change cost. Every review still exposes all details and a bare request leaves scope to the agent. | Misses both reported needs. |
| Minimal change, shorten the printed list | One local revision to presentation. The same broad request can still inspect unrelated kinds and mix decisions with fixes. | Misses the stated scope and classification outcomes. |
| Target structure, choose scope at entry and classify results at presentation | Two local changes plus the corresponding contract, examples and checks. Costs one exchange for an unclear request. Preserves review depth and reduces recurring reading. | Selected by the proposal's focus and attention goals. Reversible within the existing skill. |

## Architecture check

The architecture search for the skill name, documentation review, review entry, explicit invocation, ranked groups,
decision-first presentation and the skills preset found placement in `ARCH-05-1-containers` lines 197–202,
`ARCH-05-2-components` lines 78–83 and selection in `ARCH-07-deployment` lines 223–228.
`ARCH-05-2-components` lines 175–179 cover a separate sweep.
The change keeps each preset, runtime boundary and deployment path intact.
