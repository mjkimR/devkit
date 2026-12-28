---
id: MAT-oss-dispatch-trial-design
title: Evidence for comparing open-source dispatch runners
summary: "Defines the native control and separates what a local fixture can establish from what needs a live model or lead."
created_at: 2026-12-12
---

# [MAT-oss-dispatch-trial-design] Evidence for comparing open-source dispatch runners

At `567d14f8c395868c6a85494da845d0b52c942098`, `CAP-DLV-codex-dispatch` covers both a CLI and an
Antigravity skill. The latter calls the global tool under `ADR-global-tool-dispatch-invocation`.
`SPEC-dispatch-package` identifies Neon as the lead console. `CAP-DIST-agent-projections` §3 sets
native defaults at projection time. A console name, preset or runner alias cannot identify the model
that served an individual request. The dated environment inventory and upstream links in
`MAT-oss-dispatch-candidates` guide selection only. Recheck versions and resolve those links to
the tested revision during Development.

## Comparison choices

| Planning option | What it can establish | Cost and limit |
| --- | --- | --- |
| Inspect published interfaces and launch arguments | Which candidate advertises the requested inputs | Cheap to repeat. A successful request can still use a fallback or a replayed conversation. |
| Compare matched trials with native dispatch and separate UI runs | Which effects a maintainer can reproduce and which controls remain local | Requires provider access and isolated test data. Keep a blocked result if the evidence is unavailable. |

The second option tests both outcomes of open source agent dispatch. A survey alone leaves the decisive
runtime questions open. Start with MCO because the survey identifies a parallel invocation interface.
A missing permission to run it says nothing about an upstream feature gap.

## Evidence limits

- **Local fixtures.** Check launch refusal for invalid sandbox, model and effort. Check failures of Git
  reads, the distinction between a failed command and a failed run, error precedence and preservation of
  partial results. Compare lock ownership, process lifetime, status fields, raw event retention and
  fingerprint changes with the exercised cases in `CAP-DLV-codex-dispatch` §3. Synthetic events can test
  error handling. They cannot prove the live provider honored a grant or resumed a session.
- **Live development.** The native control needs an Antigravity lead able to launch, wait and resume.
  Compare requested, configured and runner-reported models with the serving model in provider evidence
  for each turn. Check context with a synthetic value from the prior turn withheld from the resume prompt
  and checkout. Require native thread identity independently. Observe the grant set on both turns,
  including the Git common directory, uv cache and prior grants. A denied attempt by an outer sandbox
  establishes only that sandbox's protection. Attribute the refusal to its actual owner.
- **Live critique.** Bind the input digest to each session's attachment or observed image read. Compare
  each answer with the withheld visual key. Keep peer transcripts, the key and other trial outputs outside
  each reviewer's readable inputs. Capture separate findings before synthesis. A common path, queue times
  or the lead's own review cannot establish independent parallel access.

## Scope check

The report owns measurements only. `ARCH-05-2-components` retains the Codex feature and its dependencies.
`ARCH-05-3-command-plugins` and `ARCH-07-deployment` retain global tool invocation and distribution.
No command, stored format, feature edge or reusable skill changes. Model levels keep their projection
meaning. Test labels do not add domain entities. The trials observe failures without changing recovery,
roles or approval ownership under `ARCH-04-1-ecosystem-boundaries` §4 and `CAP-DLV-delivery-roles`.
Recheck the report against the tested versions and confirm the delivery diff contains no runtime or
Living Spec change.
