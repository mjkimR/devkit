# Playbook offers and exact lookup

## Offer at intake

- Name the candidate as `<bundle>/<playbook>` with what it does, in one line next to the classification statement.
  "Playbook `development/adr-consolidation` consolidates ADRs. Confirm to use it, or decline to continue as ordinary work."
- Treat confirmation as explicit invocation for this task only. Follow the playbook's one-line guard.
  Confirming `development/adr-consolidation` or `development/feedback-consolidation` authorizes its deletions at `session` depth.

## Exact lookup

Retrieval grants no execution authority. For an ID question or rule remediation alone, stop after the requested
information or prescribed lookup or search.

1. For an invoked ID or alias, a run scheduled by the user with the exact ID or a confirmed offer,
   run `devkit playbook get <bundle>/<playbook>` in the synchronized workspace.
   Use the supplied selector, even for a previous asset ID like `development/adr-compaction`.
2. If lookup fails, stop and report the error. Never substitute a ranked result or retry with search.
   On `PLAYBOOK_ALIAS_AMBIGUOUS`, request the exact asset ID.
3. Use the returned `bundle` and canonical `id` for the playbook identity.
   If `context.required` is true, run `context.argv` once per agent context and again after context loss.
   If false, skip the load.
4. Apply the bundle constitution and relevant instructions. Read the complete returned `body`.
   For development playbooks, keep the resolved task and load only its selected context. Inspection grants no authority.
   Resolve needed relative resources from the parent of `source.path`.
5. Check prerequisites. If context, source or a prerequisite is unavailable, stop and report the blocker.
   Continue as ordinary work only on the user's decision.
6. Before execution, classify at router step 2 using the playbook's stated depth and scope.
   At `session` depth skip Unit creation. Never lower a Unit or a proposal under review.
   For a Unit or proposal, record the canonical playbook ID in `spec.md` or the proposal's Planning decisions.
7. Preserve workflow gates, permissions and user constraints. A schedule grants no future gated approval.
   Follow the procedure through its completion conditions with fresh progress and no nested playbook search.
