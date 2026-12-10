# Tests checklist

Assess the user-selected suites against repository evidence and the user's aims: coverage, cost, resources, runner
settings and scheduling. Keep the consumer's test ownership, tier names, required checks and integration approvals.
Weigh findings against the aims recorded at intake (responsiveness, resource budget, tolerated late failure
detection); ask nothing during the sweep, and record a missing aim as an assumption.

## 1. Native contract

- Read the agent guide, test guide, scripts, runner configuration and actual CI commands and triggers. Record each
  native command with its coverage, exclusions, overlap, required or optional status, prerequisites and trigger.
- Keep affected-selection full fallbacks and required final integrated-result checks, and lint, type, rule and
  frontend checks beside tests.
- Count nightly or manually dispatched CI as evidence only when it actually ran. A Python pass establishes neither
  browser behavior nor native or storage compatibility.
- Directory names and tier labels prove neither E2E existence, cost nor independence; inspect what broad commands
  collect.

## 2. Resource inspection before running

- Read collection hooks and fixtures before invoking any test or collection: configuration sources, databases, model
  downloads and providers, temporary files, subprocesses, ports and async sockets.
- Use disposable test data and documented test services; never contact paid providers, use real credentials or modify
  product data. Leave a command with an unknown resource boundary unexecuted, recorded as `not_run` with the unknown
  resource.
- A database guard in one fixture does not protect other URL inputs. Check isolation between overlapping runs as well
  as between workers of one run; a per-worker name alone can collide across runs.
- Report a missing required check as `not_run`; name the coverage an optional skip does not establish.

## 3. Timing baseline and markers

- If the intake recorded `no tests`, run nothing: record the test files found and the missing command as a coverage
  gap, and assess the suites by reading only.
- After the resource inspection, run the selected suites once with the runner's slowest-tests report (pytest:
  `pytest --durations=0 -rxXs`) and give finders that output; split setup, call and teardown, and read dominant setup
  time as fixture cost.
- List skip, xfail and focus markers (`rg -n 'mark\.(skip|xfail)|pytest\.skip\(|\.skip\(|\.only\('` or the
  runner's equivalent) with the run's skip summary. Flag a committed focus marker, a skip without a reason, a skip
  older than six months (`git blame`) and an xfail that now passes.

## 4. Execution groups and ownership

- Recommend frequent unit and integration iteration and selective E2E where needed to show changed behavior; never a
  blanket full-E2E policy.
- Before proposing asynchronous or deferred groups, establish independently runnable groups from supported native
  commands and map their combined coverage to every required check. If the split is unclear, overlapping or absent,
  keep the existing required commands synchronous; never fabricate an E2E tier or empty coverage. Resolve overlapping
  commands first: a duplicate run reduces neither blocking nor run count.
- Keep required native checks synchronous in a worker's assigned worktree, including necessary selective E2E; keep
  the Host's asynchronous launch, wait and cleanup out of worker payloads. Devkit, a harness, a spec workflow and a
  verifier subagent are optional.
- A pass applies only to its tested revision and selection: an ancestor's pass does not cover a descendant.
- A proposed change to a required check, CI trigger or branch policy is its own contract-change finding.

## 5. Findings

- One finding per concrete problem, with its observed boundary or resource and its validation.
- A test that asserts nothing the code under test decides, or passes with the behavior removed, is `P1`.
- Check each selected test against these smells:
  - waits: a fixed sleep or timeout instead of waiting on a condition;
  - isolation: order dependence, shared mutable state, a real clock, timezone or unseeded randomness, a live external
    service, or a resource left open after teardown;
  - setup: one general fixture where each test needs a slice, or copy-pasted cases that one parametrized test holds;
  - assertions: none, existence only (`is not None`, a non-empty length), a broad exception type, one that never runs
    (an un-awaited async expectation, an assertion inside `try`/`except: pass`), an expected value computed by the code
    under test, or many unexplained asserts in one test;
  - mocks: asserting that a mock was called instead of what the code produced, a mock without a spec, or patching
    below the system boundary;
  - target: pinning exact messages or private structure, exercising the framework instead of the project's code, or
    a test-only method or flag in production code.
- A long suite is no permission to remove coverage; keep benchmark and stress work where its contract puts it.
- Claim no speedup or default change without comparable measurements: same revision, lockfile, environment and
  selected tests, with node IDs, outcomes, skips and cleanup compared, not only counts. Report Host blocking
  separately from run count, native duration, setup and resource contention; otherwise keep the current settings.

## 6. Pytest

Read this section when the consumer uses pytest and runner configuration or concurrency is in scope; assess other
runners with their native commands.

- Record installed pytest and plugin versions and exact commands; read `testpaths`, markers, collection hooks, async
  fixture lifetimes and collection-time effects first.
- Keep marker spelling; path-derived markers are an ownership convention, not proof of purity or network
  independence.
- Session fixtures run per worker under `pytest-xdist`; worker caps establish no isolation between overlapping runs.
  Read the installed version's help before proposing flags.
- Compare serial with a parallel candidate using one warm-up and three interleaved repetitions on an idle machine, for
  runner settings only (a speed finding uses the performance protocol); differing skip sets make variants unequal.
- Prescribe no worker count, scheduler or fixture scope for all consumers.
