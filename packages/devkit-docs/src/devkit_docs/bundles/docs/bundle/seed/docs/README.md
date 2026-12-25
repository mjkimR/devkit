# Documentation Guide

Use the document formats to describe the implementation and choices the project retains.

## Where to file a delivery choice

Put shared project values in `direction/steering/` and area values in `direction/steering/<area>/`.
Keep a feature's intent under `direction/intents/<area>/`. File an adopted rationale under
`decisions/records/` and an open proposal under `work/proposals/`.

| Statement | Edit here |
| --- | --- |
| A delivery command's interface promise | Keep the interface in `behavior/capabilities/delivery/` and link the governing subject. |
| A delivery rule before transfer | Edit its owning capability in the same directory. |
| The rule after transfer | Edit only `direction/invariants/delivery/INV-<slug>.md`. Keep its model in the adjacent `INV-<slug>/model/`. |
| How the command works | Explain the mechanism in `system/designs/delivery/`. |
| What a term means | Edit `reference/background/glossary.md`. |

A design or glossary cannot change the interface. Reserve the invariant path until the project supports that kind.

| Directory | Focus Area |
| --- | --- |
| **`system/architecture/`** | System structure with arc42 and C4 |
| **`decisions/records/`** | Current choices, context and reasons |
| **`behavior/capabilities/`** | Behavior and business rules |
| **`behavior/usecases/`** | Actor goals, steps and acceptance scenarios |
| **`behavior/ux/`** | UX Documents |
| **`system/designs/`** | Implementation design: formal DESIGN IDs for mechanisms, worked examples and datasheets, one `<area>/DESIGN-<slug>/design.md` bundle each; independent details are peer bundles, parent-owned support lives in the bundle |
| **`system/domain/`** | Domain models: formal DOMAIN IDs for concepts, identities, relationships and lifecycles, at `<area>/DOMAIN-<slug>.md` |
| **`reference/operations/`** | Operations: formal OPS IDs for symptom/evidence → existing action owner → normal-state observation |
| **`decisions/materials/`** | Research evidence and experiments |
| **`reference/development/`** | Setup, verification and collaboration |
| **`reference/background/`** | Background: `glossary.md`, `glossary.yaml` and project topics |

Run `uv run devkit get-context docs` before document work. Read the applicable writing instructions and steering bodies.
Capabilities and use cases link both ways. Describe retained behavior in current documents.
The project's selected development approach defines approvals, change tracking and decision retention.
