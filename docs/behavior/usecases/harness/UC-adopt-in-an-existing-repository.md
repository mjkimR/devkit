---
id: UC-adopt-in-an-existing-repository
title: Adopt Spec-Driven Delivery in an Existing Repository
summary: "A developer selects the paired development bundle in an existing repository and brings the SDD rules to a passing baseline without rewriting legacy documents first."
area: harness
primary_actor: Developer maintaining a consumer repository
supporting_actors:
  - AI coding agent running the brownfield-adoption playbook
status: active
created_at: 2026-10-13
capabilities:
  - CAP-HARN-agent-guidance
  - CAP-GOV-spec-rules
  - CAP-HARN-command-mount
  - CAP-DLV-sdd-baseline-adoption
  - CAP-DOCS-docs-bundle
---

# [UC-adopt-in-an-existing-repository] Adopt Spec-Driven Delivery in an Existing Repository

## 1. Goal

- **Goal**: install devkit-development, make both task entries available, and get `devkit rules check`
  passing before legacy content is migrated, so that new work follows the Living Spec immediately while legacy
  documents move over through normal work instead of a big-bang rewrite
- **Scope**: the devkit-development package: its `development` bundle deployed by `devkit sync`, its `devkit spec` commands mounted
  in devkit's executable, its spec rules and its `brownfield-adoption` playbook
- **Path distinction**: This path contains legacy rule debt and permits gradual migration. An explicit adaptive-development
  baseline request instead follows `UC-adopt-sdd-from-adaptive-development`, which verifies retained product evidence before
  activating SDD and does not automatically contain or move legacy documents.
- **Trigger**: the developer decides to adopt spec-driven delivery in a repository with existing code, docs and agent
  instructions
- **Preconditions**: the repository is managed with `uv` and devkit; its current state is committed as a rollback
  point. For a legacy installation, first follow the [paired upgrade](../../../../guides/install/paired-development.md) and preserve existing work.

---

## 2. Main Success Scenario

1. The developer adds devkit-development to the project's development dependencies; the package registers the
   `development` bundle and both command groups through entry points (`CAP-HARN-command-mount`).
2. The developer checks `uv run devkit sync --dry-run --format json` for overlapping topics,
   runs `uv run devkit add development` and verifies docs is selected. The system deploys the `development` bundle's `core` preset to
   `.devkit/managed/development/`, projects its skills and role contracts into each agent host and adds the guidance pointer
   line to the root `AGENTS.md` block, installing six shared docs guides and missing project starters with core (`CAP-HARN-agent-guidance`).
3. The developer confirms that the `devkit spec` commands answer through the project's `devkit` executable with the
   installed devkit-development version (`CAP-HARN-command-mount`).
4. The developer runs the rules; the spec rules check the Markdown already under `docs/` and `specs/` and report
   violations in the legacy files (`CAP-GOV-spec-rules`).
5. The developer asks the agent for the `brownfield-adoption` playbook, or confirms the one-line offer `spec` intake
   makes for a request to adopt devkit here (`CAP-HARN-agent-guidance`).
6. The agent retains canonical formal documents and their artifacts, then moves the selected legacy Markdown under `docs/reference/materials/_legacy/`, which the spec rules leave free-form, without
   editing any rule (`CAP-HARN-agent-guidance`, `CAP-GOV-spec-rules`).
7. The agent reruns the rules; the check passes (`CAP-GOV-spec-rules`).
8. Later agent sessions read the constitution through the guidance pointer, route SDD tasks through the `spec` skill
   and migrate legacy content to warranted formal owners as work touches it (`CAP-HARN-agent-guidance`).

---

## 3. Extensions

- **1a.** The developer explicitly requests an adaptive-development baseline before activation: the agent follows
  `UC-adopt-sdd-from-adaptive-development` (`CAP-DLV-sdd-baseline-adoption`); this legacy-containment use case ends without
  automatic moves or a claim that asset installation establishes baseline readiness.

- **2a.** The developer does not want the bundle: they skip `devkit add development`, because the bundle is not
  auto-selected, or run `devkit remove development` if it is already selected. The system deploys none of the
  `development` bundle's managed files or projections, while the `devkit spec` commands stay mounted through their entry
  point. An optional `[presets] development = false` entry also leaves the bundle undeployed and keeps it out of the
  `BUNDLE_UNSELECTED` notice (`CAP-DIST-sync-and-transactions`). The use case ends after step 3.
- **2b.** The project uses a different name for an architecture chapter. Sync recognizes its chapter number or ID.
  The owner resolves any other overlaps manually before applying sync and resumes at step 3.
- **6a.** A file must stay at its path (a tool reads it there), or the developer chooses to fix a rule's debt in
  place: the agent records the deferral the developer decided as a `.devkit/config.toml` entry with its reason in a
  comment directly above it; resumes at step 7.

---

## 4. Postconditions

- **Success guarantee**: the `development` bundle and the `devkit spec` commands are installed, the root `AGENTS.md` block
  carries the guidance pointer, `devkit rules check` passes, legacy files sit under `docs/reference/materials/_legacy/`, and
  every added configuration entry carries the decision that justifies it.
- **Minimal guarantee**: `devkit sync` preserves project-authored files under `docs/` and `specs/`; no rule is edited to make
  the check pass; a deferral exists only where the developer decided it.

---

## 5. Acceptance Criteria (Given / When / Then)

### Scenario 1: Installation exposes the bundle and the commands
- **Covers**: main success scenario (steps 1 to 3)
- **Given**: a repository managed with `uv` and devkit
- **When**: the developer runs `uv add --dev devkit-development` and `uv run devkit add development`
- **Then**: `.devkit/managed/development/` holds the `core` preset, the root `AGENTS.md` block gains the `development-pointer`
  line, and `uv run devkit spec --version` prints `[VERSION: devkit-spec <version>]`

### Scenario 2: Maintains shared guides and supplies project starters
- **Covers**: main success scenario (step 2)
- **Given**: a repository with its own `docs/` tree
- **When**: `devkit sync` deploys `docs:core`
- **Then**: six shared area guides and missing starters are installed, preserving project notes

### Scenario 3: Seeds only the missing skeleton files
- **Covers**: 2b
- **Given**: a repository with its own `docs/README.md` and ARCH-03-system-context.md in its architecture directory
- **When**: the developer runs `devkit sync`
- **Then**: sync omits ARCH-03-context.md, preserves `docs/README.md` and writes the remaining missing starters

### Scenario 4: Contains legacy documents without rewriting them
- **Covers**: main success scenario (steps 4 to 7)
- **Given**: the developer asked for the `brownfield-adoption` playbook or confirmed its intake offer, and
  `devkit rules check` reports violations in legacy Markdown under `docs/`
- **When**: the agent follows the playbook
- **Then**: the legacy files move under `docs/reference/materials/_legacy/`, no rule is edited, and `devkit rules check` passes

### Scenario 5: Records a remaining deferral as a decided configuration entry
- **Covers**: 6a
- **Given**: a legacy file that a tool reads at its current path
- **When**: the developer decides to keep it there and the agent contains it
- **Then**: the deferral is a `.devkit/config.toml` entry with a comment stating the developer's reason, no rule is
  edited, and `devkit rules check` passes

### Scenario 6: Opts out of the bundle
- **Covers**: 2a
- **Given**: a project that wants the `devkit spec` commands but not the bundle, with no `development` entry under
  `[presets]` in `.devkit/config.toml`
- **When**: it runs `devkit sync` without `devkit add development`
- **Then**: the `development` bundle's managed files and projections are not deployed; with `development = false` the
  result is the same, and the `BUNDLE_UNSELECTED` notice does not name the bundle

### Scenario 7: Separates verified adaptive-development adoption from legacy containment
- **Covers**: 1a
- **Given**: the developer asks to adopt SDD from the retained adaptive-development product
- **When**: the agent selects the adoption path
- **Then**: it uses the explicit baseline procedure, keeps adaptive development during preparation and performs no automatic legacy containment

### Canonical formal content and useful legacy detail

- **Given** canonical DOMAIN/DESIGN/OPS documents with supporting artifacts beside ID-free legacy detail,
- **When** the agent inventories and later migrates the selected content,
- **Then** canonical documents remain current, warranted detail receives the core formal destination and repaired ingress,
  and actual history stays historical without invented delivery records.
- **Covers**: main success scenario, steps 6–8 (`CAP-DLV-sdd-baseline-adoption`, `CAP-GOV-spec-rules`).
