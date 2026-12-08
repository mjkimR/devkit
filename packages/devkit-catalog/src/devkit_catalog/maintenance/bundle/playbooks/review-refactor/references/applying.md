# Applying agreed changes

Read §1 before a decision round that proposes changes, and the rest once the round approved them. The repository's
development workflow decides how each work item is planned and run.

## 1. Work items and route

1. Put the batch's agreed behavior-preserving changes into one work item; make each approved contract change its own
   work item (§8).
2. Route each work item through the repository's development workflow, classified by that workflow's own criteria;
   state the route and the edited paths in the decision round.
3. The batch's write scope is the edited paths the decision round states for its agreed changes, following edits
   included. Keep every edit inside it.

## 2. Branch and edit tasks

Follow the repository's development workflow; without one, apply the work item on its own branch. Never discard
changes the run did not write (dirty paths recorded at intake, or edits the user made since); stop and have the user
commit, stash or exclude them.

## 3. Subagent edits

Give an editing subagent the agreed edits and a write scope inside the batch's. Neither it nor you adds a
suppression, exception, ignore entry, rule setting or check bypass (for example `--no-verify`) to make a change pass;
resolve the placement or return the change to the decision round.

## 4. Commits and verification

Verify and commit each change separately with its preservation evidence (`criteria.md` §4). After an agreed removal,
recheck what only the removed path reached; remove what became unreachable within the agreed change and its write
scope, and record each one you keep or defer, with the reason.

## 5. Review

Have the work item's final diff reviewed before integration, briefed with each change's preservation claim; fix each
confirmed difference or return it to the decision round as a behavior change.

## 6. Report

Put the work item's report in the final response and the commit body: what changed and why, the approved behavior
changes, every breaking change (each compatibility-policy removal with the inputs it no longer accepts), the
verification results and what is left for follow-up.

## 7. Integration

Integrate only after the report, through the repository's integration path and its own integration approval, or
without a repository policy the user's explicit approval; the decision round never supplies it.

Once the work item integrates or stops, update the run report's outcome with its integration state.

## 8. Contract removals

- The decision round may approve removing a command, option, public interface or compatibility path.
- Before approving a removal, list the accepted decisions and the capability or architecture contracts that state
  the removed behavior; the work item's intent and write scope include those documents and the decision change they
  need.
- Route each approved removal as its own work item through the repository's normal development workflow, classified
  by its own criteria, with the contract and documentation updated; keep it apart from the batch's
  behavior-preserving work item and never route it as a refactor.
- Exception: a compatibility path covered by the declared compatibility policy (no external consumer for that
  package) is a behavior-preserving removal in the batch's work item; its change record still names the inputs no
  longer accepted.
