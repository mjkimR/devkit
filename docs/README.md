# Documentation Guide

devkit combines Spec-Driven Development (SDD) with arc42 and the C4 model.
The docs bundle maintains the shared area READMEs. Use existing contracts and guides first.
Reserve a sibling `LOCAL.md` for area-specific guidance with no existing home.

---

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

### Who handles a small fix?

Before framing design options, read every active Markdown file directly in the project's
`docs/direction/steering/` in full, including `README.md`. Steering gives project goals.
For the recurring trade-off, find the Intent records and compare the two entries.

```sh
uv run devkit docs choices --subject delegation --namespace global --text
```

Follow the Situation and Basis in [Adaptive delegation](direction/intents/delivery/adaptive-delegation.md)
and [explicit orchestration](direction/intents/distribution/explicit-delegation.md).
No Invariant owns delegation here. Each Capability gives its rule and the ADR explains the choice.

- Under `CAP-DLV-adaptive-development#host-discretion`, the Host can fix and test directly or delegate.
  `ADR-adaptive-host-discretion` §4 leaves the method open. Section 5 explains the cost of less
  uniform checks. `ADR-project-steering-reading` §4 fixes the timing of the design read.
- Under explicit `/kit-orchestrate` with subagents and no tighter parent or workflow limit,
  delegate diagnosis, fix and test together if no decision intervenes
  (`CAP-DIST-essential-bundle#active-delegation`, `CAP-DIST-essential-bundle#unit-size`).
  `ADR-active-orchestrate-delegation` §4 sets that rule. Section 5 records the accepted cost in
  time and tokens. The coordinator can keep one trivial action if briefing would take longer and
  neither delegation nor independent verification is required. A fix plus its test exceeds that exception.

Move existing files manually to the grouped paths above. Compare occupied destinations before moving files.

## 1. Documentation Directory Map

For the reasons behind these groups, start with [document use](direction/intents/documents/documents-in-development.md).
To trace a specific purpose through its parent group, run a query such as
`uv run devkit docs choices --subject docs-knowledge --mode sdd --text`.

| Directory | Focus Area | Description |
| :--- | :--- | :--- |
| **`system/architecture/`** | [System Architecture](system/architecture/LOCAL.md) | System blueprints (C4 L1-L3, runtime sequences, deployment infrastructure, cross-cutting concepts) |
| **`behavior/capabilities/`** | [System Capabilities (Living Spec)](behavior/capabilities/README.md) | Permanent functional capabilities and contracts partitioned by area (`CAP-<AREA>-<slug>`) |
| **`direction/decisions/`** | [Architecture Decisions (ADR)](direction/decisions/README.md) | Context and rationale for critical technology selection and structural decisions (`ADR-<slug>`) |
| **`behavior/usecases/`** | [Use Cases](behavior/usecases/README.md) | How each actor reaches a goal: main success scenario, extensions, postconditions, acceptance criteria (`UC-<slug>`) |
| **`behavior/ux/`** | [UX Documents](behavior/ux/README.md) | What a person sees and operates: one screen, modal or panel per document, linked from the use case steps it serves (`UX-<slug>`) |
| **`direction/invariants/`** | Invariant Documents | Every behavior rule of one subject: which states, results and changes are allowed (`<area>/INV-<slug>.md`, its TLA+ model under `INV-<slug>/model/`) |
| **`direction/intents/`** | Intent Records | Settled trade-offs that recur, one ID-free file each (`<area>/<key>.md`); read them with `devkit docs choices` |
| **`system/designs/`** | Implementation Design | Formal DESIGN IDs for mechanisms, worked examples and datasheets, one bundle per design (`<area>/DESIGN-<slug>/design.md`); parent-owned support lives in the bundle, and independent details are peer bundles |
| **`system/domain/`** | Domain Models | Formal DOMAIN IDs for concepts, identities, relationships and the meaning of lifecycle states (`<area>/DOMAIN-<slug>.md`; support under `<ID>/artifacts/`) |
| **`reference/operations/`** | Operations | Formal OPS IDs for symptom/evidence → existing action owner → normal-state observation (flat `OPS-<slug>.md`; support under `<ID>/artifacts/`) |
| **`work/roadmap/`** | Milestones | Planned and active milestone themes (`MS-<slug>.md`); see `work/roadmap/README.md` |
| **`_archive/`** | Archive | Retired Living Spec documents and done or dropped milestones, kept resolvable under the same kind directories (`_archive/behavior/capabilities/...`, `_archive/work/roadmap/...`) |
| **`reference/materials/`** | [Reference & Spikes](reference/materials/README.md) | Research and evidence under `YYYY-MM/YYYYMMDD-<slug>/` by collection date |
| **`reference/knowledge/`** | Knowledge | Verified findings from internal and external sources |
| **`work/proposals/`** | Proposals | Pre-spec proposals that plan uncertain work (`PROP-<slug>`) |
| **`reference/development/`** | Development & Collaboration | Local environment setup, Git workflow, commit/PR conventions, CI/CD pipelines, and CLI/API quick references in `reference/development/reference/` |
| **`reference/background/`** | Background | Project-wide background read on demand, one ID-free file per topic with `title` and `summary` frontmatter: `glossary.md` (ubiquitous terminology), `ux-objects.md` (UX object register) and `glossary.yaml` (search synonyms); `devkit get-context docs` lists each `.md` file's title and summary |

---

## 2. Interaction Principles Between Documents

1. **Orthogonal M:N Relationship Between Capabilities and Use Cases**:
   - A use case may traverse multiple functional capability areas.
   - `behavior/capabilities/` and `behavior/usecases/` cross-reference each other via Markdown Frontmatter (`usecases:` and `capabilities:`).
2. **Separation of Durable Backbone (`docs/`) and Ephemeral Task Specs (`specs/`)**:
   - `docs/` is the permanent Living Spec maintained throughout the system lifecycle.
   - Sprint/ticket task specifications reside in `specs/`; completed bundles remain in place as work history.
   - Completed work reconciles changed core architecture and rules back into `docs/` (Reconciliation).

---

## 3. Harness Collaboration & Living Spec Governance

1. **AI Agent Collaboration via Skills**:
   - With `devkit-development` installed and `development` selected, use `/adaptive-dev` for Adaptive tasks, `/spec <intent>` for SDD, `/spec-next` for orientation, and `/spec-feedback` for capturing friction or improvement observations.
2. **On-Demand Guidance Loading**:
   - Project-wide coding standards, domain constraints, and architectural guidelines are instructions, listed with their read conditions by `devkit get-context <bundle>`.
   - Deterministic checks are rules (`devkit rules check`), occasional procedures are playbooks (`devkit playbook search`).
3. **Living Spec Reconciliation**:
   - `docs/` is the durable source of truth. Temporary sprint checklists and PR task lists belong in `specs/`.
   - Upon task completion, all changes to contracts, capabilities, and system behaviors must be reconciled into `docs/`.

## 4. Finding Module Documentation

Follow a capability’s `entrypoints` to its packages and check their roles in `ARCH-05-1-containers`.
For example, `UC-read-formal-document` leads through `UX-browse-formal-documents` to
`CAP-VIEW-repository-viewer`. For delivery handoffs, compare `UC-plan-and-hand-off-a-proposal`
with `UC-drive-development-to-integration`. Follow `ADR-decision-ledger` for supersession.

- Behavior and contracts: `behavior/capabilities/<area>/CAP-<AREA>-<slug>.md`.
- Component structure, dependencies, and runtime flows: `system/architecture/ARCH-*.md`.
- CLI usage, configuration, error codes, and library examples: [Module References](reference/development/reference/README.md).

Module references point to the durable capability and architecture documents; maintain each contract there once.
Refer to ID-bearing documents by full ID; use ordinary links for quick references and other documents without IDs.
