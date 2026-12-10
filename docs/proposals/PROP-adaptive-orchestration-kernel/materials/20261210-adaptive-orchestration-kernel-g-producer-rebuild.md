# g-producer rebuilt on the kernel (reference consumer)

Target shape for the g-foundation follow-up. Implementation is g-foundation's own work; this proposal only fixes the
shape the kernel must serve. Current state: `materials/20261210-adaptive-orchestration-kernel-evidence.md` section 2.
The user ruled that g-producer's current shape and g-foundation's adaptive-production-entry decision record constrain nothing.

## 1. What g-producer becomes

A domain bundle that the project selects beside `adaptive-dev` and that plugs into the kernel only through its
extension file and its own assets. It ships no entry skill of its own for ordinary production work: `/adaptive-dev`
is the entry, and g-producer's routes and context documents give it the game-production flow (decision D2 and `q3`
recommendation; under `q3` (b) it keeps a thin entry skill that delegates to the kernel references).

| Extension point | g-producer contribution |
| --- | --- |
| `entry.read` | Phase table (concept, first playable, vertical slice, production batch, release candidate) and production-process rationale, read by the entry at start |
| `entry.routes` | Play-evidence reference for observation work; the reframe skill for frame re-examination; backlog-hygiene for backlog cleanup |
| `roles` | Overlays extending kernel roles: `planner` (foundation-modules, mechanics-design and Godot slot rules), `implementer` (`uid://`, `.tscn` ownership, godot-dev, scenario presets), `reviewer` (godot-review checklists); domain roles `play-critic` and `build-critic` (own subagent assets) |
| `checks.task` | Godot format and lint on touched `.gd`; a manual `uid://` check on added lines (`--forbid-manual-uid` today); scoped GUT or simulation tests by path |
| `checks.batch` | `just verify` (the project's complete suite) is project config, not g-producer; g-producer adds the headless smoke run |
| `gates` | `playtest` (play-critic lenses, normal entry at first playable, transitions and release candidate) and `milestone` (build-critic with paired probes) |
| `evidence` | `devkit game shot`, `devkit game play-probe pair|helper`, with outputs in the project's evidence root |
| `boundary.hub_only` | `project.godot`, export presets, `uv.lock` |
| `docs.path_owners` | `scenes/` and `resources/` to the DESIGN or UX documents named by the project; `assets/` ignored |
| `current_context.headings` | Play evidence index and pilot branches, appended to the kernel's headings |

## 2. What g-producer keeps (domain)

play-critic, build-critic, play-evidence, production-process, the phase table, Godot role overlays, Godot checks,
reframe, backlog-hygiene with `check_backlog.py`, and the `devkit game` tools (g-tools).

## 3. What g-producer drops in favor of the kernel

| Dropped | Replaced by |
| --- | --- |
| `scripts/wave_boundary.py` | `devkit adaptive boundary snapshot|check|audit` (literal prefixes; Godot scene overlap becomes a planner overlay rule) |
| `scripts/check_handoff_links.py` and `references/resume.md` record format | Kernel current context and `devkit adaptive context check` (under `q5` (a)) |
| production-planner, implementation-worker, implementation-reviewer, production-documenter, production-interviewer subagents | Kernel roles planner, implementer, reviewer, documenter, clarifier plus g-producer overlays |
| `references/development.md` wave and tier text | Kernel references and the tier contract |
| `references/documents.md` sync procedure and the `docs-code-sync` step after integration | Kernel batch-end document step from `devkit adaptive plan --tier batch` |
| SKILL.md orchestration steps 1-4 and its 12 KiB budget pressure | Kernel entry; domain text moves to context and route documents |
| `delivery-core` `delivery-checks` duplicate | Kernel tier contract |

## 4. Migration notes for the g-foundation follow-up

1. Wait for the devkit release that ships the kernel; pin it in g-foundation and the consumer.
2. Add `adaptive/extension.toml` as a `document` asset of the g-producer bundle and the overlay and context documents
   it names; run `devkit adaptive extensions check` and a `devkit adaptive plan` snapshot test in g-tools tests
   (replacing the script assertions in `tools/g-tools/tests/test_production_subagents.py` L12, L284, L405, L482 and
   `test_producer_slices.py` L17).
3. Remove the two scripts, the five neutral subagents and the SKILL orchestration text; drop or shrink the SKILL
   size-budget test.
4. Supersede g-foundation's adaptive-production-entry and producer-skill-entry decision records with a decision to build
   on the kernel; update `CAP-TOOLS-adaptive-production` rules 1, 7, 11, 13, 14 and section 4 and
   `UC-produce-a-playable-game-milestone`.
5. Retire `delivery-core` `delivery-checks` or reduce it to a pointer to the kernel tiers.
6. Consumer (g-workshop-mercenary): select `adaptive-dev` and the rebuilt g-producer, re-sync (the installed 0.4.0
   projection is stale), move the project's complete check (`just verify`) into `[adaptive]` project checks, and
   rewrite `.devkit/adaptive-dev.md` to the kernel headings with a current `Source:` commit.
7. Close the open feedback the rebuild resolves: `producer-skill-budget-exhausted`, `reviewer-probe-output-in-worktree`
   (evidence root), `phase-router-current-name-trace`.
