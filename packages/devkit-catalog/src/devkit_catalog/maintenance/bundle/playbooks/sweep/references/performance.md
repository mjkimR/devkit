# Performance checklist

Find measured cost in operations the user selects: wall time, subprocess count or peak memory. Every number the
report states comes from the protocol below; a profile or another session's numbers are context only.

## 1. Measurement protocol

Record each target as an exact argument list with working directory, environment, metric and the user's goal, and the
machine, operating system, runtime versions and load at intake.

1. Time the real process from outside; an in-process timer misses startup, shutdown and child processes.
2. Hold each variant as an argument list or script, never an unquoted shell variable (zsh does not word-split it).
3. Use an installed benchmark tool (for example `hyperfine`), else a short loop of your own that meets every item
   below; add the checks a tool's own summary lacks.
4. Discard at least one warm-up run per variant; run at least five repetitions per variant, interleaved (old, new,
   old, new).
5. Check each run's exit code and compare its output digest (stdout, stderr, written files, with variant paths
   normalized) with the other runs of its variant; drop and record a failing or differing run and add runs until five
   succeed.
6. Report median, minimum, range and run count per variant, each labelled `warm` or `cold` (caches cleared the
   documented way before every run); read peak memory over the whole process tree; measure both when the
   operation keeps a persistent cache, and treat the first run after a code or cache-format change as a warm-up.
7. Noise floor: per variant drop the slowest run and take the range of the rest; the floor is the larger range of the
   two variants (the single range for a baseline). Report a median difference below it as "no measurable change". If
   one outlier decides the result, run five more per variant.
8. Measure on a quiet machine: no edit task or verification running; record load before and after, and repeat if it
   rose.
9. Run old and new against the same input in the same session; load the old code from an extracted copy (for
   example `PYTHONPATH` at a `git archive` of the previous revision) and confirm once, outside the timed runs, that each
   variant loads the code you meant.
10. For a composite operation, time its components unprofiled and check that their sum explains the total; record an
    unexplained remainder as its own component.

## 2. Attribution traps

Confirm every profiled share unprofiled before it becomes a finding; drop one below the noise floor and count it.

- Profiler inflation: a tracing profiler skews shares toward many small calls; time the function directly, or run a
  probe with the work removed or replaced by its cached answer.
- Child processes: an in-process profiler shows a subprocess only as waiting; trace process creation and look for
  repeated identical calls.
- Garbage collection: its cost lands on whatever code runs when it triggers; measure collector time and object counts
  for code that builds large object graphs.
- Cold against warm: profile each state separately after its own warm-up.
- Startup and imports: measure them alone (an import-time trace, a no-op run).

## 3. Candidates

Read the code in the selected operations for these candidates; small test fixtures hide most of them:

- Per-call construction: an HTTP client, database engine or pool, or a compiled pattern built inside a function or
  loop instead of once; class-level or injected instances are fine.
- Missing timeouts: outbound HTTP calls, subprocesses or waits with no timeout, and retries with no cap or backoff.
- Quadratic membership: a list membership test (`x in items`, `.includes(`) inside a loop over another collection;
  a set or dict built once removes it.
- N+1: a query or remote call inside a loop body, lazy-loaded relations in list views and serializers, or per-item
  calls where a batch call exists. Its finding requires the counted queries or calls for a named input size, or
  `not countable` with the reason.
- Startup imports: heavy top-level imports or setup that only some commands need; measure with an import-time trace
  (`python -X importtime`) or a no-op run (`--help`).

Record per finding: mechanism of the cost (repeated work, per-item system calls, subprocesses, allocation, slower
algorithm), measurement (the section 1 result with its state, a counted total, or `not countable` with the reason),
proposed change, expected saving labelled as an estimate, risk (inputs or states where new code could differ),
classification and planned differential inputs. A `not countable` finding claims no saving.

- Prefer removing repeated work (one scan, a memo within one run, fewer processes) over micro-optimizing one call.
- Propose keep, with the reason, for a measured cost no change can remove.

## 4. Classification

Classify by observable behavior, not edit size. Behavior-preserving means that for every accepted input stdout,
stderr, exit codes, written files and their bytes, persisted formats, error behavior and the order of observable side
effects stay the same.

- A private cache format change qualifies when a version or fingerprint invalidates old entries and outputs match
  with the cache off, cold and warm.
- A memo within one run qualifies when its key covers every input that changes the answer and it never memoizes a
  failure.
- A contract change: changed output content, order or format; new state kept between runs (a cache file, a daemon);
  concurrency that can change ordering, errors, locking or resource use; changed defaults, accuracy or error
  handling; a removed option.
- If the classification depends on an input you have not checked, classify it as a contract change until the
  differential comparison shows otherwise.

## 5. Evidence a speedup's work item records

- Old and new measured by section 1, each change against the checkpoint before it, with the noise floor and the load;
  a change below the floor returns to the decision round unless approved for another measured reason (fewer
  subprocesses, lower peak memory).
- A differential comparison of stdout, stderr, exit codes and written files on the repository's corpus plus the edge
  cases that apply: empty, malformed or unclosed input; unreadable entries; symbolic link loops; differently spelled
  paths (case, Unicode normalization, relative against absolute, trailing separators); a vanished working directory
  or a file removed between listing and reading; for a cache, off, cold, warm and an entry of the previous format; for
  a memo, inputs differing only outside the key and a repeated failing call. Every difference is a contract change.
- A final interleaved measurement of every target against the intake revision; never cite per-change figures as the
  total saving.
