# Architecture Documentation

Developers and coding agents use one CLI. `devkit-dist` syncs bundles into the workspace.
The optional `devkit-agt` harness adds repository checks, delivery workflows and Git integration.

![The devkit CLI connects developers and coding agents to workspace skills, guidance, Git worktrees and commit gates.](assets/devkit-overview.svg)

For a more detailed SVG, see the subsystem map in `ARCH-05-2-components`.
For a Mermaid sequence, follow a worktree through its lifecycle in `ARCH-06-runtime-view`.
Refer to each arc42 chapter by its full document ID.

## 1. Chapters

| NN | arc42 Chapter | Document | Covers |
| :--- | :--- | :--- | :--- |
| 01 | Introduction and Goals | `ARCH-01-introduction-and-goals` | Mission, core modules, agent-first design, quality goals |
| 02 | Architecture Constraints | `ARCH-08-cross-cutting` | Layering, POSIX platforms, Python runtime, standard library boundary |
| 03 | System Scope and Context | `ARCH-03-context` | C4 L1: AI coding agents, Git work trees, package managers, host runtime |
| 04 | Solution Strategy | `ARCH-04-delivery-strategy`, `ARCH-04-1-ecosystem-boundaries`, `ARCH-04-2-delivery-policy` | Delivery lifecycle, three-axis classification, execution modes, ecosystem boundaries, policy principles |
| 05 | Building Block View | `ARCH-05-1-containers`, `ARCH-05-2-components`, `ARCH-05-3-command-plugins`, `ARCH-05-4-distribution-components` | C4 L2: package topology (`devkit-dist`, `devkit-agt`, `devkit-advisory`, content packages); C4 L3: internal modules and per-wheel layering, command plugins, distribution components |
| 06 | Runtime View | `ARCH-06-runtime-view` | Sync transactions, rule evaluation and fix cycles, workflow execution, worktrees |
| 07 | Deployment View | `ARCH-07-deployment` | Wheel distribution, Git dependency sources, projected agent directory layout |
| 08 | Cross-cutting Concepts | `ARCH-08-cross-cutting` | Agent Advisory Protocol, agent-first output sentinels, resource taxonomy, command plugins |
| 09 | Architecture Decisions | `docs/direction/decisions/` | ADRs |
| 12 | Glossary | [glossary.md](../../reference/background/glossary.md) | Ubiquitous vocabulary |

## 2. Conventions

- Chapter documents are `ARCH-<NN>[-<n>]-<slug>.md`: `<NN>` is the arc42 chapter number (never 09 or 12).
- The frontmatter `id` equals the file stem (`RULE-id-convention`); `summary` is required (`RULE-document-summary`).

## 3. Responsibility boundary

`CAP-DOCS-documentation-ownership` owns cross-role routing. Architecture retains system structure, interactions,
deployment, constraints, cross-cutting technical concepts, quality and risk. A local mechanism belongs in design
unless it establishes a system responsibility or architectural constraint; its amount of detail or numerical content
does not decide placement. Building blocks locate responsibilities, while design explains their implementation.

ADRs retain alternatives and rationale; capabilities retain observable guarantees; use cases retain actor goals.
Domain models supply conceptual meaning alongside structure and contracts, without a required authoring sequence.
Operations routes symptoms/evidence to existing action owners and normal-state observations; it does not duplicate
recovery authority. Runtime and deployment views remain system views rather than recovery procedures.
