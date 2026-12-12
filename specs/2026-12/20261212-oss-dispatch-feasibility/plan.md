---
id: PLAN-oss-dispatch-feasibility
spec: SPEC-oss-dispatch-feasibility
---

# Technical plan for `SPEC-oss-dispatch-feasibility`

## 1. Constitution & Invariant Review

None conflict. At `4764305`, the single Antigravity lead and global skill in `CAP-DLV-codex-dispatch`
and `ADR-global-tool-dispatch-invocation` still match the control. `CAP-DIST-agent-projections` §3
assigns model levels during projection. It cannot establish runtime identity.

## 2. Architecture Overview & Impact

The comparison report owns the observations for US-1 through US-3. Use one report because the
decision for each path depends on the same environment and attribution limits. Keep the prior native and MCO results as context.
Pin acpx and Orca to releases so a maintainer can repeat the comparison after an upgrade. Use synthetic provider processes for
repeatable local probes. Keep blocked live checks visible under `MAT-oss-dispatch-trial-design`.

Searching architecture for dispatch found no change to the component edges in `ARCH-05-2-components`,
plugin loading in `ARCH-05-3-command-plugins` or the tool closure in `ARCH-07-deployment`.
The report introduces no reusable format or identity algorithm, so no design changes.
Reviewer labels describe test inputs only, so domain and projection meanings stay fixed.
The Host still owns decisions and recovery under `ARCH-04-1-ecosystem-boundaries` and
`CAP-DLV-delivery-roles`. No operations routing, dependencies or migration change.

## 6. Verification & Test Plan

- AC-01 checks the retained findings against the earlier draft and confirms no development code changed.
- AC-02 exercises acpx and Orca at their accessible boundaries, repeated with one unavailable.
  Check image digest, time overlap, attribution, disagreement, missing results and unchanged inputs.
- AC-03 compares configuration and launch records across role changes. Audit the UI recommendation against
  the decision rule, per-dispatch work and upgrade assumptions.
- Recheck the final diff for private data and scope. Run `just lint-check`, `just check`,
  `just test-affected --base main`, the same with `--tier e2e`, `uv run devkit sync --check` and
  `uv run devkit rules check --ci --base main`. Reuse fixture evidence only for the same sources and setup.
