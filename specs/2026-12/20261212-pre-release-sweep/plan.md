---
id: PLAN-pre-release-sweep
spec: SPEC-pre-release-sweep
---

# Technical plan for `SPEC-pre-release-sweep`

## 1. Constitution & Invariant Review

No conflicts. Preserve `ARCH-08-1-agent-output` and `CAP-ADV-agent-advisory-protocol`. Use the existing lazy
command mechanism of `CAP-CLI-agent-cli-toolkit` and plugin mount of `ARCH-05-3-command-plugins`.

## 2. Architecture Overview & Impact

- US-1 / AC-01. Expose the toolkit's LazyGroup through the existing distribution CLI adapter. Register the
  seven spec targets by import path. This keeps wheel dependencies unchanged. Group help can still load all targets.
- US-2 / AC-02. In proposal scaffolding, bind each flag directly to its supplied value in rejection order.
- US-2 / AC-03. Move the two equal Git queries to adaptive technical helpers per `ARCH-05-2-components`.
  The context reader retains its distinct failure semantics. No feature dependency changes.
- US-2 / AC-04. Document the filter from the status handler, the module declared in the architecture config in
  `ARCH-05-1-containers`, and the module name sources in the shell runner. Link the eligibility criteria from
  `UC-drive-development-to-integration`, retaining its execution sequence.
- Design, domain and operations stay unchanged. The dispatch table, ordered option values and Git queries are
  process-local. No stored format, domain identity, launch procedure or verification obligation changes.

## 6. Verification & Test Plan

Compare CLI help, errors, policy bytes and warm process times with the original checkout. Check the import set in
a new interpreter. Run proposal rejection and adaptive plan and boundary tests, compare edge cases, and check
documentation against handlers and references. Run `just lint-check`, `just check`, `just test-affected --base main`
and the rules check on the combined changes. Measure performance separately from those checks.
