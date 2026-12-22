# Best of N

Use competing attempts only when a reproducible evaluator can distinguish acceptable results.

1. Fix the inputs, required checks, ranking metric, tie rule and attempt budget before generating candidates.
   If the metric cannot measure the requested outcome, skip the competition.
2. Give each attempt the same task and constraints. Isolate any writes within authorized, disjoint locations.
3. Run the same evaluator on each candidate. Exclude failed or unverified candidates from selection.
4. Report the strongest qualifying result, its measurements and any ties or missing checks.
   If none qualifies, report that outcome and stop at the agreed bound.

Example: among parsers that pass the same correctness suite, select the lowest median runtime on a fixed corpus.
