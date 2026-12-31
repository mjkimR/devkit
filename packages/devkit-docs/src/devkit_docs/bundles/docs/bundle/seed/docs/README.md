# Documentation guide

Start with one outcome a person can observe. For example, a merchant selects three orders and downloads a
CSV. The use case covers selection and download. The capability promises which rows appear. A design explains
how the exporter streams rows. Record each fact once and cite its owner elsewhere.

## First document

1. Run `uv run devkit get-context docs`. Use background summaries to choose which bodies to read before
   a decision. Before framing design options, read every active Markdown file directly in
   `docs/direction/steering/` in full, including `README.md` and free prose.
2. Check `uv run devkit docs list` and the directory for guides without IDs. To find decisions, follow
   `intent-writing` and start with `uv run devkit docs choices --owner <ID>`. For duplicate prevention
   outside decision discovery, use `uv run devkit docs search "export"`. For a registered package, use its
   `docs/packages/<name>/` root for local material.
3. Choose the owner below. Read `document-writing`, `living-spec-writing` and the applicable instructions
   in `.devkit/managed/docs/instructions/`. Copy the indicated file from `.devkit/managed/docs/templates/`
   into the project. Edit the project copy and remove authoring comments.
4. Give an ID-bearing document an English summary. Use `status: planned` for a proposed capability or
   use case and `active` for retained behavior. Link use cases and capabilities in both directions.
   Run `uv run devkit rules check` and check the new ID with `uv run devkit docs resolve <ID>`.

## Keep the guide current

Give readers a starting point for each common goal. Use `uv run devkit docs list` for the document
inventory and `uv run devkit docs refs <ID> --direction in` for incoming references. Keep status in the owning
document and history in Git. Avoid duplicating those results in README tables.

Keep current behavior and structure in the Living Spec. In Adaptive projects, update
`.devkit/adaptive-dev.md` in place with unfinished work, recovery details and the next action.
Keep detailed execution logs in local artifacts. Save raw sources, significant observations and their limits
under `reference/materials/`. Follow the guidance in `reference/materials/README.md`.

## Where to write

Paths are relative to `docs/`. The project owns this page and the other starting files created
by `docs:docs-skeleton`. Sync preserves edits to these files.
Both docs presets install six shared area READMEs. Sync updates them with the installed bundle.
Use existing project documents first. Reserve an optional sibling `LOCAL.md` for guidance unique to that area.

### Direction

| Path | When to write | Starting point |
| --- | --- | --- |
| `direction/steering/<topic>.md` | State an agreed project goal in plain prose, such as “Keep checkout usable with a keyboard.” No ID or header is required. Put scoped values under `direction/steering/<area>/`. | Steering documents in `living-spec-writing` |
| `direction/intents/<area>/<key>.md` | Record a recurring human trade-off, its scope, cost and basis. Check `uv run devkit docs choices --owner <ID>` before asking again. | `intent.md` |
| `direction/decisions/` | Preserve an adopted technical choice and rejected alternatives when the rationale would otherwise be lost. | `direction/decisions/README.md` and `decision.md` |
| `direction/invariants/<area>/INV-<slug>.md` | Collect all rules deciding one shared state or result. For example, when several features enforce the same order eligibility policy, give it one owner. | `invariant.md` and `invariant-writing` |

### Behavior

| Directory | Subject | Starting point |
| --- | --- | --- |
| **`behavior/usecases/`** | An actor's goal, success scenario, exceptions and acceptance examples | `behavior/usecases/README.md` and `usecase.md` |
| **`behavior/capabilities/`** | Feature scope, interface promises and rules for subjects without an invariant document | `behavior/capabilities/README.md` and `capability.md` |
| **`behavior/ux/`** | UX Documents | `behavior/ux/README.md` and `ux.md` for one screen, modal or panel and its interactions |

### System

| Path | When to write | Starting point |
| --- | --- | --- |
| `system/architecture/` | Describe system boundaries, components, runtime interactions and deployment. Start with goals and context. | `system/architecture/README.md` and `architecture-writing` |
| `system/designs/<area>/DESIGN-<slug>/design.md` | Explain a mechanism with a worked example. For data read back later, include a datasheet with location, encoding, fields and ordering. | `design.md` |
| `system/domain/<area>/DOMAIN-<slug>.md` | Distinguish concepts, identities, relationships and lifecycle states. Cite the rule owner for allowed transitions. | `domain.md` |

### Reference

| Path | What belongs here | Starting point |
| --- | --- | --- |
| **`reference/background/`** | Project topics with only `title` and English `summary` frontmatter. Keep project terms in `glossary.md` and search synonyms in `glossary.yaml`. | `reference/background/glossary.md` |
| `reference/development/` | Contributor commands, collaboration and automation. Put exact CLI or API syntax under `reference/development/reference/`. | `reference/development/setup.md`, `reference/development/workflow.md`, `reference/development/ci-cd.md` and `reference.md` |
| `reference/operations/OPS-<slug>.md` | Route symptoms and evidence to the existing recovery instructions. Describe how to recognize normal operation. | `operations.md` |
| `reference/materials/` | Raw observations, reports and experiments | `reference/materials/README.md` |
| `reference/knowledge/<topic>/` | Verified reusable findings, sources and limits. Curate only on request or in a workflow that enables it. | `knowledge.md` or `knowledge-glossary.md` |

### Work and history

Use `work/roadmap/` for milestones with observable exit conditions (`milestone.md`) and `work/proposals/`
for open proposals. The project's development approach governs planning, approval and retention.
Keep retired Living Spec documents and completed or dropped milestones under `_archive/` in the same
relative directory, for example `_archive/work/roadmap/`. Preserve their IDs and look them up with
`uv run devkit docs list --history`.
