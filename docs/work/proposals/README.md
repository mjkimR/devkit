# Proposals

A Planning space to propose and mature new features, technical spikes, or architectural improvements. Every proposal is managed as an isolated bundle directory (`PROP-{slug}/`).

---

## 1. Lifecycle Principles

- **Draft & Review (`draft` / `reviewing`)**: Scaffold the bundle using `devkit spec proposal new <slug>` and write `proposal.md`: its purpose first, then the hypothesis and spike questions.
- **Graduation (`accepted`)**: When accepted, handoff creates execution specifications under `specs/` and promotes preliminary decisions to `docs/direction/decisions/`.
- **Rejection**: the Planning branch is discarded unmerged; a lasting rejection becomes an ADR, and the draft is deleted on the base.

## 2. Bundle Layout

```text
docs/work/proposals/PROP-{slug}/
├── proposal.md            # (Required) Core proposal: purpose, background, hypothesis, spike questions
├── target-docs.md         # (Recommended) Blueprint of target Living Spec changes
├── decisions/             # (Optional) Preliminary decision records (PADR-{slug}.md)
└── materials/             # (Optional) Spikes, benchmarks, surveys
```

To assign a proposal, add its exact anchor ID to the milestone's `proposals` list.
Each proposal can belong to at most one milestone. Keep milestone IDs out of the proposal bundle.
