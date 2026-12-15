# Simplifying webhook retries

This fictional service has three proposed ways to retry delivery. The decision is whether to ship them together.
The exercise assumes the baseline below. It uses no live API or operations records.

Route retries through one job owner. Keep status lookup and failure history.
The sender can deduplicate retry requests. Only evidence from the receiver can establish whether it applied an effect.

| Case | Baseline | Combined design | Recommended minimum |
| --- | --- | --- | --- |
| Confirmed delivery failure | Support retries manually | Immediate API, scheduled job and operator script send independently | An authorized caller requests a retry and checks its job ID |
| Receiver acted but response was lost | Outcome unknown | Independent retries risk repeating the effect | Pause automatic retries until receipt or duplicate protection can be verified |
| Operator handoff | Ask the previous operator | Inspect three histories | Look up the original delivery ID and attempt history |

| Item | Decision | Responsibility that remains |
| --- | --- | --- |
| Failure history | Keep | Support and auditors inspect the original and each attempt |
| Immediate and scheduled requests | Merge | One job owner tracks execution time and duplicate requests |
| Direct support sends | Replace | Call the shared path with existing permissions and reason logging |
| Independent operator script | Remove | Preserve lookup and manual reconciliation during outages |
| Automatic retries of unknown outcomes | Defer | Establish receiver-side duplicate protection or reliable status lookup |

The shared path costs storage, caller authorization checks and manual reconciliation.
Test two customers using the same key and a scheduled retry whose caller loses permission before execution.

The strongest objection is that the shared path could fail during the very incident that requires recovery.
Simulate its loss. If independent recovery is contractually required and the shared path cannot serve it,
keep a restricted recovery route with shared deduplication and history.
