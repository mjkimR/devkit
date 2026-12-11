---
id: ADR-coordinated-0-2-0-baseline
title: Coordinated 0.2.0 version baseline
summary: "For the breaking 0.2.0 release, we give every workspace distribution and bundle version 0.2.0 in one coordinated release and keep the option for declared baselines, to start the 0.2 line from one consistent baseline, accepting rebuilt wheels for unchanged payloads."
proposal: SPEC-workspace-layout-and-docs
supersedes:
  - ADR-selective-package-versions
status: accepted
created_at: 2026-12-11
---

# [ADR-coordinated-0-2-0-baseline] Coordinated 0.2.0 version baseline

## 1. Context & Problem Statement

Under `ADR-selective-package-versions`, only distributions whose payload changes, plus their exact-pin dependents,
take the release number. Distributions are at a mix of 0.1.6 and 0.1.7. The 0.2.0 release breaks compatibility across
the layout and several packages, and the user decided that every distribution starts the 0.2 line at 0.2.0. The
release tooling has no coordinated mode: a version-only change does not count as a change, and the sealed plan
cannot be edited by hand.

## 2. Decision Drivers

- The user's decisions: every distribution and every bundle at 0.2.0, with no selective mix; selective releases
  resume after 0.2.0; the coordinated option stays in the tooling for a declared baseline release.
- Keep the release inventory, the exact pins and the sealed-plan guarantees of the existing tooling.
- Change only the version-selection clause; keep inventory, artifact and pin contracts.

## 3. Considered Options

- **Coordinated mode in the existing preparation path**: one explicit option marks every workspace distribution as
  changed with the reason `coordinated`. The plan stays sealed and reproducible.
- **Hand-edited versions plus regeneration**: refused by the preparation path, because a version-only change is not a
  change and the baseline version check fails.
- **Permanent lockstep**: answers 0.2.0 too, but reverses the selective decision for later releases without a
  driver.
- **Distributions only**: bundles keep selective versions; bundle versions in sync receipts stay mixed, against the
  user's decision.
- **Remove the option after 0.2.0**: a smaller tooling surface, but the tooling still reads the mode of the 0.2.0
  plan and a later baseline reimplements it.

## 4. Decision Outcome

- Release 0.2.0 gives every workspace distribution version `0.2.0`, with internal exact pins at `0.2.0`, through an
  explicit coordinated option of `just version-sync --baseline FILE`. The manual model wheel `devkit-embed` keeps its
  own version.
- The sealed plan records the coordinated mode, and plan recomputation (`just version-check`, `just release-build`,
  the CI release workflow, prepare/revert/prepare) reads it from the same-release plan, so no later step needs the
  flag.
- Every bundle also takes `0.2.0` in this release.
- From the release after 0.2.0, the selective rules of `ADR-selective-package-versions` apply again, with the 0.2.0
  inventory as the baseline.
- The coordinated option stays in the release tooling, tested and documented, after 0.2.0. A later release uses it
  only when a decision record declares that release a coordinated baseline and supersedes the selective clauses for
  it, as this decision does for 0.2.0.
- Supersedes in part `ADR-selective-package-versions`: for release 0.2.0 only, the clause that only payload-changed
  distributions and their exact-pin dependents take the release number, and the clause that a bundle advances only on
  its own change (stated in `ARCH-07-deployment` 1.1). All other decisions remain in force.

## 5. Consequences

- Unchanged payloads get rebuilt wheels with new versions and URLs in 0.2.0; their 0.1.x wheels stay published.
- The 0.2.0 plan drops the retired `devkit-mcp` from its packages and requirements. The embedded 0.1.7 baseline still
  records what 0.1.7 shipped.
- `ARCH-07-deployment` 1.1 states the one-release exception and the coordinated option's use only for a declared
  baseline release.
- The release tooling keeps a small, permanent coordinated-mode surface with its tests.

## 6. Confirmation

- The committed 0.2.0 plan lists every workspace distribution at `0.2.0`, with reason `coordinated`.
- `just version-check --baseline <0.1.7 inventory>` and `just release-build v0.2.0 --baseline <0.1.7 inventory>`
  pass on the release commit without a mode flag; tests cover prepare, check, build and prepare/revert/prepare in
  coordinated mode.
- Every bundle manifest version in the plan is `0.2.0`.
- No `devkit-mcp` occurs in the plan's `packages`, `closure` or any `requires`.
- A test retains a completed coordinated plan, takes its inventory as the baseline and prepares the next release
  without the flag: only payload-changed distributions and their exact-pin dependents advance, and unchanged bundles
  keep their version.
