# 5. Integration

Start with the current inventory, relevant earlier proposals and new options.
For a standalone cleanup, start with the current product.

## Simulate coexistence

Trace the same normal case and consequential exception through three designs.

1. Baseline. Record what someone must find, decide, configure, verify and recover.
2. Combined design. Add all compatible changes, including prior recommendations.
   Branch on incompatible choices and mark dependencies and assumptions.
   If there are no additions, reuse the baseline.
3. Candidate minimum. Keep a complete path to the outcome and repeat the trace after convergence.

Use the representation that exposes collisions, such as a navigation map, service sequence or ownership table.
Show the path from setup through routine use, failure and recovery.

## Check interaction costs

- Trace each shared decision across request fields, client defaults, settings and policies in scope.
- Compare who decides and what takes effect when inputs agree, conflict or are missing, or when no rule matches.
  For example, if a policy selects a reviewer, check whether a caller can choose one when no policy matches.
- Compare reusing or extending the existing capability with keeping separate paths.
- Identify the distinct responsibility, permission or lifetime each separation protects, if any.
- Check which paths own the same state or compete for the primary action.
- Trace effort shifted into configuration, hidden defaults, background calls or support.
- Check whether a combined view reveals restricted counts or lets someone act under the wrong identity.
- Look for conflicting sources of truth, partial effects, duplicate requests and states nobody can explain.

When comparing counts or costs, define the unit and mark estimates separately from measurements.
Keep qualitative risks visible.

Carry the three traces, collisions, dependencies, affected owners and essential tasks into convergence.
Withhold endorsement of the combined design until each essential task has a viable recovery path.
