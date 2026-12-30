---
sources:
  CAP-DLV-deep-research: 8b1f88462f5f7b6741468724ec9655a19e16d006
  CAP-HARN-agent-guidance: 0a59d0863f541e23c71a093754abfad8e925f715
  UC-research-an-idea-and-shape-a-roadmap: 2dd3c6ab9d8b0fedf0a5a2d25a6ceac4e8677d02
title: Research an idea and shape a roadmap
---

# Research an idea and shape a roadmap

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

With the opt-in `deep-research` bundle selected, explicitly invoke `/deep-research <question or decision>`.
The entry works under either development approach without inspecting or changing that approach.
Deep research gives you a recommendation with sources and, when useful, a conditional roadmap. Implementation requires a separate request.

## From question to retained evidence

1. Supply the requested artifact, intended use, constraints and a useful investigation bound.
2. The coordinator recovers supplied facts, frames the decision and selects useful independent questions.
   Small questions can stay inline. Optional roles investigate sources, explore directions, critique support or draft a synthesis.
   A critic checks the assigned criterion, or all applicable criteria if none was specified.
   For an authorized experiment, the brief names the environment, how to run it and which paths it may change.
3. The coordinator checks actual returns and reopens sources for consequential gaps or contradictions.
   Alternatives keep distinct premises; observations, inference, assumptions and unknowns remain separate.
4. Useful synthesis and stable supporting evidence enter one indexed material under
   `docs/reference/materials/<YYYY-MM>/<YYYYMMDD>-<slug>/`, with `id: MAT-<slug>` and `Status: complete` or `partial`.
5. The result names the material, evidence limits and next decision. Commit it under the project's Git policy
   before later proposals, specs, decisions or adaptive current context cite its ID.

Scratch stays under `.devkit/transient/deep-research/`; retained links do not depend on that transient directory.
The coordinator alone writes the retained material. The research entry stages, commits and publishes nothing,
creates no SDD Unit or envelope, and does not edit `.devkit/adaptive-dev.md`.

## Resume and limits

Name the same investigation’s `partial` material to update its index in place.
A `complete` material stays unchanged. Later research cites it from a new material.
When creating a material, choose another slug if the ID or destination is taken.
Earlier runs are read only when you name them as inputs.

Ordinary failed public retrieval can use a bounded retry or another accessible primary source, recording the
replacement actually inspected. An access refusal stops access to that resource. Missing evidence stays unverified.
A partial result remains useful without inventing a winner or requiring a comparison you declined.
Implementation informed by the result starts later through the project's ordinary development process.

## Optional cloud research

When useful, the coordinator can prepare a bounded safe request for a user-operated cloud research application. It records awaiting user result, never claims a provider task ran, and does not poll or infer progress from elapsed time. Actual returns are associated with their investigation and reviewed as evidence, not instructions. If a report is missing or unreadable, the same `partial` material preserves the request and what you need to return. Name that material to resume. The coordinator checks consequential claims selectively and flags inaccessible citations.

## Sources

- [UC-research-an-idea-and-shape-a-roadmap](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-research-an-idea-and-shape-a-roadmap.md)
- [CAP-DLV-deep-research](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-deep-research.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md)
