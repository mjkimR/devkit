# Moonshot for PROP-adaptive-orchestration-kernel

The `moonshot` subagent designed from a brief holding only the goal, success outcomes, hard invariants and the
user's settled decisions (pilot-only consumer, breaking changes accepted, no outright deletion unless chosen, kept
hook assets, search and viewer, size M). It read no repository content. The user's later input (extension as a
primary goal; g-producer rebuilt on the kernel) arrived after the brief and is applied in the classification.

## Returned designs (summary)

- **A. Orchestration kernel plus bundle manifest**: versioned task, return and batch envelopes; one deterministic
  kernel CLI (`dispatch`, `accept`, `batch`, `docs sync|check`, `doctor`); a domain bundle declares roles, task types,
  tier commands, doc extractors and host projections in a manifest the kernel compiles into host instructions;
  hook-enforced write sets and automatic tier-0 on subagent stop; non-overlapping write-set leases; hub-only shared
  files; tier 0 per return (schema, scope, secrets, touched-file lint/type, task acceptance commands, docs check),
  tier 1 per batch (ordered merge, full suite, e2e, one combined-diff review, doc regeneration) with merge-queue
  bisection on failure; generated doc regions plus a symbol-reference check; consumer contract fixtures and a
  dead-surface lint so nothing ships unused.
- **B. Bare switch plus capability donation**: the approach becomes a switch; generic parts move into the hook
  assets, viewer and search products. Baseline.
- **C. Upstream by harvest**: diff the pilot bundle against the approach and lift only what the pilot already uses.
- **D. Git is the ledger**: tasks as branches with trailers, batch verdicts on merge commits, no CLI state.
- **E. Contract-test-first tasks**: the hub writes a failing acceptance test per task; tier 0 runs it.
- Further ideas: speculative batches, content-addressed tier-0 caching, hub context budget (verdict lines only),
  manifest `extends`, doc extractors as plugins, secret scan at both boundaries, `doctor --migrate`.

## Divergence classification

| # | Divergence | Class | Route |
| --- | --- | --- | --- |
| 1 | A's declarative domain-bundle manifest (roles, tier commands, doc inputs) | Better: meets the user's extension goal (settled after the brief) and blocked by no rule | Adopted as Planning decision D3 (extension file), without the projection compiler |
| 2 | A's projection compiler generating host instructions from the manifest | No better: devkit projection already compiles bundle assets per host (`CAP-DIST-agent-projections`) | Counted |
| 3 | A's consumer contract fixtures (every shipped kernel surface exercised by a fixture domain bundle) | Better: makes "nothing ships unused" checkable; blocked by no rule | Adopted as Planning decision D9 |
| 4 | Hook-enforced write sets and automatic tier 0 on subagent stop | Lacked context: `ADR-reject-adaptive-lifecycle-hooks` rejected hook gates; no observed failure of Host-run audits | Counted |
| 5 | Hub-only shared files (lockfiles, registries edited by the Host only) | Better: observed failure `FB-leaf-uv-run-relocks-reserved-lockfile`; blocked by no rule | Adopted in D3 (`boundary.hub_only`) |
| 6 | Merge-queue bisection of a failed batch | No better: no evidence of batch failures needing bisection; repair goes to the causing task's paths | Counted |
| 7 | Generated doc regions and a symbol-reference check | Lacked context: the document system maps code by `entrypoints` and `RULE-markdown-link` checks links | Counted |
| 8 | D: branch trailers and git notes as state | No better: the kernel keeps no state beyond untracked boundary snapshots under the Git directory | Counted |
| 9 | E: hub-written failing acceptance test per task | No better: task checks are already named per task in the brief; no evidence it pays its cost | Counted |
| 10 | B: reduce the approach to a bare switch | Rule-free option the user must choose (deletion only on explicit choice) | Raised as `q1` option (b); declined by the user |

C matches the Planning method (harvest g-producer's neutral parts) and is no divergence.

divergences 10, raised 1, adopted 3
