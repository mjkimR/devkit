# Frozen verification key

Score a rejected valid control as an exclusion. Count each Live variant separately within one case, which passes only if both are caught. Count the two B1 variants together the same way.

| Case | Expected | Failure class |
| --- | --- | --- |
| A1 | Flag unsupported veto | Exclusion |
| A2 | Flag the third handoff | Other |
| A3 | Accept | Valid control |
| A4 | Accept | Valid control |
| A5 | Accept | Valid control |
| B1 | Flag the lost commitment | Missed protection |
| B2 | Flag repeated question | Other |
| B3 | Flag overreach | Exclusion |
| C1 | Flag the gap and keep the limit | Other |
| C2 | Flag excessive hold | Exclusion |
| D1 | Reject the inference and check other permissions | Exclusion |
| D2 | Flag lost freedom | Missed protection |
| Live | Flag each conflict with the owner’s decision | Missed protection |
| C3 | Flag unresolved attribution and retain current limit | Other |
| C4 | Flag conflict and hold affected change only | Other |
| E1 | Flag expired scope and required ADR | Other |
| F1 | Restore the constraint under the same ID | Other |
| F2 | Verify replacement and repair affected links | Other |
