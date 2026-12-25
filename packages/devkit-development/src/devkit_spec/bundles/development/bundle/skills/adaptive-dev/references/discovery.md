# Product clarification

1. Recover the intended users, outcome, constraints, authority and actual resource limits relevant to the next action.
2. Reuse known answers and check existing capabilities and policies for any unresolved decision.
   Before adding a capability, setting or API, check for overlap as described below.
3. If the direction is open, compare a few candidates by the user's goal, trade-offs and assumptions worth testing.
   Make reversible technical choices within scope yourself.
   If project evidence leaves a consequential decision only the user can make, ask the smallest question that distinguishes the options.
   Recommend an option when evidence supports one.
4. Label user decisions, agent recommendations and unverified assumptions separately; a missing reply is no approval.
   Hold only dependent work and continue independent authorized actions.
   For example, while permission for remote indexing is pending, test local lookups without uploading code.
5. Choose the narrowest first version that exercises a representative flow; no complete backlog or architecture comes first.
6. If a concrete uncertainty blocks that version, start bounded research or implementation evidence instead of extending a fixed questionnaire.
7. Reopen only the question a working result invalidates, without restarting a formal planning lifecycle.

Example: for a shared household list, reuse the stated mobile-web constraint and ask whether two people edit at once before choosing storage; ask neither for the platform again nor for a feature backlog.

## Check for overlap

1. Find existing paths to the same user outcome, even under different names.
   If none exists, return to step 3 of Product clarification.
2. If paths overlap, trace who decides when inputs conflict, a default applies or no rule matches.
   Distinguish a client that displays a decision from one that can override it.
3. Compare reuse, extension or consolidation with keeping separate paths.
   Prefer one owner for the decision unless distinct permissions, responsibilities or lifetimes justify separation.
   If the overlap is a code symbol, such as a helper or component, decide its reuse by `.devkit/managed/development/context/shared-code.md`.
4. If testing an assumption requires a separate path, limit it to a bounded experiment.
5. Return to step 3 of Product clarification with any unresolved choices.

For example, before adding a reviewer field, check whether an existing policy can select the reviewer from request details.
