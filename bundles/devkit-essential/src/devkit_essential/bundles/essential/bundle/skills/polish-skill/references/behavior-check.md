# Behavior check

## Select cases

1. From the snapshot and inventory, name each changed decision, its expected action and the
   observable failure. Pick up to three realistic prompts that cover the highest risks first.
   Include one near-miss. Combine related branches in a prompt and report any uncovered decisions.
2. Match the evidence to the change.
   - For a model-invoked listing change, test a positive match and a near-miss using only the
     name, description and prompt. Ask whether to load the skill and why. For a listing-only
     change these comparisons suffice unless another execution check is required.
   - For an explicit-only listing change, test an in-scope invocation and an out-of-scope
     invocation. Verify both the supported action and the refusal or scope response. For other
     explicit-only checks, use an out-of-scope invocation as the near-miss.
   - For procedure or router edits, exercise the changed branch and check prerequisite order,
     which files open and when. For delegation, inspect the actual brief, boundaries and return.
   - For recovery or authority edits, include a failure or denied action. Check who may repair,
     when to stop and what evidence is needed to resume. For an output edit, check the required fields.
   - For other required runs, exercise the uncertain or high-stakes step or the user's scenario.
     For a model-invoked near-miss, use only the listing and prompt to check the load decision.

## Compare

1. For each case use two fresh `role-worker` subagents, one per version. Run independent cases and
   versions in parallel when capacity and isolated inputs allow. Otherwise serialize with fresh contexts.
   If the required role is missing, stop that check, name it and report the gap without substitution.
2. For execution, give each run its own scratch copies of mutable inputs. Substitute their absolute
   paths in the otherwise identical prompt, including any embedded paths. Name the run's exclusive
   scratch write boundary. If a live path cannot be isolated, use a read-only dry run and report the gap.
   Match the directory layout and dependencies each version needs, or report the comparison limit.
   Pass only the corresponding skill path, scoped prompt, safety instructions and log request.
   Keep the comparison and expected answer private. Stop before real destructive actions,
   credentials, commits, publication or external calls and report the intended action instead.
   Request an ordered log of files opened and steps taken at the end of each return.
3. Compare both logs and outputs to the affected obligations and the output contract. Check that
   the positive case triggers and the near-miss stays out of scope. A dry run verifies a plan only.
   If both versions miss a rule, report the shared gap. Propose cutting it only if redundant.
   If the new run skips a needed reference, repair its read condition. If it repeatedly rereads
   a section needed throughout, move that section back to `SKILL.md`.
4. Only if differing outputs leave the better result unclear, give a fresh `reviewer` the prompt and
   both outputs in random order without version labels. Ask which better serves the prompt and why.
   If unavailable, report that judgment as unresolved without substituting another role.
5. Restore any regression. Remove additions that neither improve the run nor preserve an obligation.
   Rerun affected cases after fixes. Stop on equivalent results without adding prompts to find a difference.

Report each prompt, observed verdict, fixes, evidence limits and uncovered branches. Never infer that a
changed target policy is authorized from a better result.
