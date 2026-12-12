# Performance checklist

Find measured cost in operations the user selects: wall time, subprocess count, query count or peak memory. Every
number the report states comes from the protocol below; a profile or another session's numbers are context only.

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
- Missing timeouts: outbound HTTP calls, subprocesses or waits with no timeout, and retries with no cap or backoff, or
  retries of non-idempotent requests.
- Quadratic membership: a list membership test (`x in items`, `.includes(`) inside a loop over another collection;
  a set or dict built once removes it. Sorting, parsing or serializing inside a loop when the result does not depend
  on the iteration is the same cost.
- N+1: a query or remote call inside a loop body, lazy-loaded relations in list views and serializers, or per-item
  calls where a batch call exists. Its finding requires the counted queries or calls for a named input size, or
  `not countable` with the reason.
- Query minimization: full objects or `SELECT *` where a few fields are used; unbounded list queries; the same read
  repeated in one request or run; counting by loading rows; writes in loops the store can batch; independent I/O run
  sequentially; blocking work on an event loop; unbounded caches or queues; work redone when nothing changed.
- List detail: trace bodies, blobs and nested trees from the query through the endpoint and serializer to the
  fields the caller reads. If detail never reaches the caller, check whether projecting fewer fields internally
  preserves every observable effect.
  - If the caller selects by summary and opens one body, compare existing concise modes with detail by stable key.
  - Count requests for the whole task, including any N+1 introduced by the split.
  - Keep bulk access when all bodies are needed. Preserve access controls, ordering, pagination and errors.
  - Treat a changed default, schema or output as a contract change even with a fallback flag.
    Name affected callers or unknown published use.
  - Report payload bytes separately from speedups measured under section 1.
- Indexes: columns in `WHERE`, `JOIN` and `ORDER BY` of the queries found above that no schema or migration indexes;
  use `EXPLAIN` when a database is available.
- Startup imports: heavy top-level imports or setup that only some commands need; measure with an import-time trace
  (`python -X importtime`) or a no-op run (`--help`). Startup is hot for CLIs, hooks and per-invocation handlers, and
  cold for long-running servers.
- HTTP conditional requests, only when the repository serves HTTP: cacheable `GET` responses without `ETag` or
  `Last-Modified`, or validators sent but `If-None-Match` and `If-Modified-Since` never answered with
  `304 Not Modified`. Check the semantics of RFC 9110 (validators and conditional requests): a strong `ETag` changes
  with the representation's bytes, `If-None-Match` takes precedence, a 304 has no body and repeats the headers a 200
  would send, and per-user responses carry `Vary` or `Cache-Control: private`. Prefer the framework's built-in
  support.

Record per finding: mechanism of the cost (repeated work, per-item system calls, subprocesses, allocation, slower
algorithm), measurement (the section 1 result with its state, a counted total, or `not countable` with the reason),
proposed change, expected saving labelled as an estimate, risk (inputs or states where new code could differ),
classification and planned differential inputs. A `not countable` finding claims no saving.

- Prefer removing repeated work (one scan, a memo within one run, fewer processes) over micro-optimizing one call.
- Propose keep, with the reason, for a measured cost no change can remove.
- Propose defer for an unmeasured speedup claim, a schema or index change, or an architecture-level fix (a cache
  layer, a queue).

## 4. Guards

- Count queries with what the repository already has: ORM query logging, a test-time counter, `EXPLAIN` or the APM.
- Never propose a cache to hide N+1; fix the access pattern first. Eager loading everything is its own over-fetch.
- Concurrency changes error handling and ordering: check partial failure, rate limits and transaction boundaries.
- A new timeout exceeds the slowest legitimate call; take it from observed latencies or existing configuration.
- Leave cold paths alone: one-off scripts and rarely run admin commands.

## 5. Classification

Classify by observable behavior, not edit size. Behavior-preserving means that for every accepted input stdout,
stderr, exit codes, written files and their bytes, persisted formats, error behavior and the order of observable side
effects stay the same.

- A private cache format change qualifies when a version or fingerprint invalidates old entries and outputs match
  with the cache off, cold and warm.
- A memo within one run qualifies when its key covers every input that changes the answer and it never memoizes a
  failure.
- A contract change: changed output content, order or format; new state kept between runs (a cache file, a daemon);
  concurrency that can change ordering, errors, locking or resource use; changed defaults, accuracy or error
  handling; changed HTTP caching behavior; a removed option.
- If the classification depends on an input you have not checked, classify it as a contract change until the
  differential comparison shows otherwise.

## 6. Evidence an agreed speedup records

- Old and new measured by section 1, each change against the checkpoint before it, with the noise floor and the load;
  a change below the floor returns to the decision round unless approved for another measured reason (fewer
  subprocesses, fewer queries, lower peak memory).
- A differential comparison of stdout, stderr, exit codes and written files on the repository's corpus plus the edge
  cases that apply: empty, malformed or unclosed input; unreadable entries; symbolic link loops; differently spelled
  paths (case, Unicode normalization, relative against absolute, trailing separators); a vanished working directory
  or a file removed between listing and reading; for a cache, off, cold, warm and an entry of the previous format; for
  a memo, inputs differing only outside the key and a repeated failing call. Every difference is a contract change.
- For conditional requests: a first request returns 200 with a validator, a repeat with `If-None-Match` returns 304
  with no body, and after a change a request returns 200 with a new validator.
- A final interleaved measurement of every target against the intake revision; never cite per-change figures as the
  total saving.
