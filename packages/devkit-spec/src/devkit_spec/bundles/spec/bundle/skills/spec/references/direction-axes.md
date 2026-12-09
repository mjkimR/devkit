# Direction axes

Read this when Planning weighs a design, routes a `moonshot` divergence or compares options, and when a `challenger` tests its procedure items 1, 2 and 6. It owns the direction axes, the evidence rule and the meaning of "better". [Planning](planning.md) owns the routing and the questions; [review loop](review-loop.md) owns severity.

## Axes

1. **Structural coherence and retired complexity**: one owner per fact or rule, boundaries that match ownership, and the complexity a change removes.
2. **Reversibility and lock-in cost**: what a later change of direction costs, and whether it can be undone locally.
3. **Recurring cost against immediate cost**: the cost every later change pays against the cost paid once now.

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
