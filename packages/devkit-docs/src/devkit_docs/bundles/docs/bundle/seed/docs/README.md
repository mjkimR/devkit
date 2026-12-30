# Documentation Guide

Use the document formats to describe the implementation and choices the project retains.

## Where to file a delivery choice

Put shared project values in `direction/steering/` and area values in `direction/steering/<area>/`.
Keep a feature's intent under `direction/intents/<area>/`. File an adopted rationale under
`direction/decisions/` and an open proposal under `work/proposals/`.

| Statement | Edit here |
| --- | --- |
| A delivery command's interface promise | Keep the interface in `behavior/capabilities/delivery/` and link the governing subject. |
| A rule of what is allowed, for a subject with an invariant document | Edit only `direction/invariants/delivery/INV-<slug>.md`. Its model is in the adjacent `INV-<slug>/model/`. |
| Such a rule for a subject without one | Edit its owning capability. |
| How the command works | Explain the mechanism in `system/designs/delivery/`. |
| What a term means | Edit `reference/background/glossary.md`. |

A design or glossary cannot change the interface.

| Directory | Focus Area |
| --- | --- |
| **`system/architecture/`** | System structure with arc42 and C4 |
| **`direction/decisions/`** | Current choices, context and reasons |
| **`behavior/capabilities/`** | Purpose, scope and interface of each feature, and behavior rules of subjects without an invariant document |
| **`direction/invariants/`** | Every behavior rule of one subject, at `<area>/INV-<slug>.md` |
| **`behavior/usecases/`** | Actor goals, steps and acceptance scenarios |
| **`behavior/ux/`** | UX Documents |
| **`system/designs/`** | Implementation design: formal DESIGN IDs for mechanisms, worked examples and datasheets, one `<area>/DESIGN-<slug>/design.md` bundle each; independent details are peer bundles, parent-owned support lives in the bundle |
| **`system/domain/`** | Domain models: formal DOMAIN IDs for concepts, identities, relationships and the meaning of lifecycle states, at `<area>/DOMAIN-<slug>.md` |
| **`reference/operations/`** | Operations: formal OPS IDs for symptom/evidence → existing action owner → normal-state observation |
| **`reference/materials/`** | Raw evidence saved without judging future use |
| **`reference/knowledge/`** | Verified internal and external findings with their sources and limits |
| **`reference/development/`** | Setup, verification and collaboration |
| **`reference/background/`** | Background: `glossary.md`, `glossary.yaml` and project topics |

Run `uv run devkit get-context docs` before document work. Read the applicable writing instructions.
Use background summaries to choose which bodies to read before a decision.
Before framing design options, read every active Markdown file directly in the project's
`docs/direction/steering/` in full, including `README.md` and free prose.
Capabilities and use cases link both ways. Describe retained behavior in current documents.
The project's selected development approach defines approvals, change tracking and decision retention.
