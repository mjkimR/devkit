---
id: MAT-essential-review-p3
title: Essential review and triage evidence
created_at: 2026-12-12
---

# [MAT-essential-review-p3] Essential review and triage evidence

Baseline `567d14f8c395868c6a85494da845d0b52c942098`. The scout examined the same assets after the
status-only change at `a074c56598bab9d99ef33331eafa5ac3c41fe6a3`.

## Findings

Paths below start at `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/`.

- `orchestrate/roles/code-reviewer.md:7-23` defines two grades and a two-count return.
  `orchestrate/SKILL.md:35-38` sends P1 to implementers. The skill's carried stance ends before Routing.
- `review-triage/SKILL.md:15-58,70-102,108-148,153-190` accepts existing claims or fresh review.
  Changing Guardrails alone leaves two-grade instructions in the delegated entry, the verifier handoff,
  assignment of final grades and summary. Each prior finding gets status on follow-up.
- `wc -c` returned 3,371 bytes for `orchestrate/SKILL.md` and 9,775 for `review-triage/SKILL.md`.
  The latter has 2,513 bytes available under the 12,288-byte test limit.
- Under `bundles/devkit-essential/tests/integration/bundles/essential/`, `test_orchestrate_skill.py:91-97`
  asserts P1, P2, exclusions and the cap. It does not forbid an additional grade.
  `test_explicit_skills.py:79-101,136-154` checks size, isolation and explicit invocation.
  Neither checks P3 routing. `devkit docs show` confirmed evidence links on
  `CAP-DIST-essential-bundle#code-reviewer-role`, `CAP-DIST-essential-bundle#orchestrate-routing` and
  `CAP-DIST-essential-bundle#review-triage`.
- `CAP-DLV-delivery-workflows` grades review envelopes. `CAP-DLV-maintenance-sweep#priorities` and
  `code-sweep/SKILL.md:107-110,161` count taste-only P3 without presenting it. Neither governs this report.
  No external agent convention or parser compatibility is assumed.

## Planning comparison

| Option | Immediate cost | Effect on caller and maintenance |
| --- | --- | --- |
| Two grades | None | Neither route carries the improvement. |
| Reviewer alone or pass through supplied labels | Fewer edits to triage | Triage loses suggestions or trusts unsupported grades. Fresh reviews still diverge. |
| Both independent routes | Two aligned rubrics, one capability owner and paired tests | All routes preserve evidence. Recheck both texts on threshold changes. |

Caller visibility and noise control select the last option. A shared runtime or inter-skill reference would break
`CAP-DIST-essential-bundle#self-contained-skills`. All options are local text changes.

## Scope checks

Searching architecture for orchestration, review-triage, code-reviewer, review rounds, P1–P3 and devkit-essential
found package and deployment ownership in `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-1-containers`,
`ARCH-05-2-components`, `ARCH-05-4-distribution-components` and `ARCH-07-deployment`.
`ARCH-04-2-delivery-policy` restricts stored modes. `ARCH-04-delivery-strategy` governs SDD review effort.
No matching requirement prescribes this severity output. `ADR-essential-delegation-package` retains skill selection
and fallback policy. The original proposal for `SPEC-orchestration-reply-style` was a draft with no Development branch.
