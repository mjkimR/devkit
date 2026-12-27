# Direction axes

Read this when Planning weighs a design, routes a `moonshot-designer` divergence or compares options, and when a `challenger` tests its procedure items 1, 2 and 6. It owns the direction axes, the evidence rule and the meaning of "better". [Planning](planning.md) owns the routing and the questions; [review loop](review-loop.md) owns severity.

## Axes

1. **Structural coherence and retired complexity**: one owner per fact or rule, boundaries that match ownership, and the complexity a change removes.
2. **Reversibility and lock-in cost**: what a later change of direction costs, and whether it can be undone locally.
3. **Recurring cost against immediate cost**: the cost every later change pays against the cost paid once now.

## Check structural coherence

Before adding or changing a capability, setting or API, find existing paths to the same outcome, even under different names.

1. Trace who controls the result through the proposed path and each existing path, including defaults and fallbacks.
2. Check which rule wins when inputs conflict and who decides when an input is missing or no rule matches.
3. Distinguish a path that makes its own decision from one that forwards inputs or displays the result.
4. If paths overlap and the evidence rule below puts structural coherence at stake, compare reuse or extension with keeping separate paths.
   For consolidation, name the surviving owner and the duplication removed.
   For separation, name the distinct authority, responsibility or lifetime it protects.
5. If the overlap is a code symbol, such as a helper or component, decide its reuse by `.devkit/managed/development/context/shared-code.md`.

For example, if a policy selects a reviewer, check whether a caller can choose one when no policy matches.
A second form that only displays the selected reviewer adds no decision authority.

## Evidence rule

- Count a structural or long-horizon argument only with evidence observable now that the cheaper option itself creates or keeps the later cost:
  - a repeated patch of the same failure;
  - a recorded pending requirement or `[planned]` rule;
  - a documented recurring cost;
  - a second statement of one fact or rule that the cheaper option itself creates;
  - a surface whose later change cannot be undone locally: a release, a persisted-data migration, deletion of user data, a contract with external consumers.
- Treat touching a document contract or an accepted decision alone as no evidence.
- Apply the rule to arguments for more scope and against a minimal change alike: an abstraction, layer or placeholder without such evidence is unbacked complexity.
- An axis is at stake when one option is worse on it with such evidence. When no axis is at stake, ask no tradeoff question and compare no extra options.

## Better

A design, divergence or option is better when, with evidence, it meets the goal, a success outcome or a settled decision better, or wins on an axis, and it fails no agreed acceptance criterion. Neither the smaller nor the larger change is better by default.
