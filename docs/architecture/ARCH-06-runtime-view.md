---
id: ARCH-06-runtime-view
title: Runtime View
summary: "Runtime scenarios: transactional bundle synchronization, rule evaluation and repair, and task worktree workflows."
status: active
created_at: 2026-10-17
---

# [ARCH-06-runtime-view] Runtime View

- **arc42**: §6 Runtime View
- Components: `ARCH-05-2-components`. Cross-cutting: `ARCH-08-cross-cutting`.

---

## 1. Scenario 1: Transactional Bundle Synchronization (`devkit sync`)

`devkit sync` ensures atomic deployment of bundle assets and projections into consumer repositories:

```mermaid
sequenceDiagram
    participant Dev as Agent / Engineer
    participant CLI as devkit sync
    participant Dist as devkit_dist.features.distribution
    participant Journal as .devkit/transient/
    participant Target as .devkit/managed/ & Projections
    participant Receipt as .devkit/installation.json

    Dev->>CLI: devkit sync
    CLI->>Dist: SyncSelection.execute()
    Dist->>Dist: Discover installed bundles & presets
    Dist->>Journal: Write journal of pending changes & previous state (flushed before any disk change)
    loop For each selected asset
        Dist->>Target: Write/update managed files & projections
    end
    Dist->>Target: Update root AGENTS.md guidance block
    Dist->>Receipt: Commit installation receipt atomically
    Dist->>Journal: Remove transaction journal
    Dist-->>CLI: Report sync statistics & notices
    CLI-->>Dev: [SYNC: create=N update=N remove=N seed=N dry_run=yes|no]
```

If an error or process termination occurs midway, the next `devkit sync` stops with `TRANSACTION_PENDING`, and an explicit `devkit sync --recover` reads `.devkit/transient/` to roll back modified files to their previous clean baseline.

---

## 2. Scenario 2: Governance Rule Evaluation & Autofix (`devkit rules check|fix`)

```mermaid
sequenceDiagram
    participant Dev as Developer / Hook
    participant Engine as devkit_agt.features.rules
    participant Cache as Workspace Cache
    participant Scanner as Rule Scanners

    Dev->>Engine: devkit rules check [--staged]
    Engine->>Cache: Build snapshot index (Git or Working Tree)
    loop For each rule active in the run's phase (linter runs linter rules, hygiene runs every rule except change-scoped ones)
        Engine->>Scanner: Evaluate rule against targets
        Scanner-->>Engine: Return list of Violations
    end
    alt When running under `fix`
        Engine->>Scanner: Apply deterministic repairs
        Engine->>Engine: Re-evaluate convergence
    end
    Engine-->>Dev: Print [SUMMARY: errors=N warnings=N fixed=N]
```

---

## 3. Scenario 3: Task Worktree Lifecycle (`devkit worktree start|finish`)

On the local route, the Host runs development checks in the task worktree and requests integration from the
base checkout. A successful integration includes cleanup.

```mermaid
sequenceDiagram
    participant Host
    participant Base as devkit in base checkout
    participant Git
    participant Task as Task worktree

    Host->>Base: worktree start
    Base->>Git: Create branch and linked worktree
    Base-->>Host: Task worktree path
    Host->>Task: Commit changes and run checks
    Task-->>Host: Checks pass, no open workflow issues
    Host->>Base: integration prepare
    Base-->>Host: Revisions and cleanup scope
    Note over Host,Base: Integration authorized
    Host->>Base: integration integrate
    Base->>Git: Merge task branch into base
    Base->>Git: Remove clean worktree
    opt Branch deletion enabled
        Base->>Git: Delete merged task branch
    end
    Base-->>Host: Landed revision, verification pending
```

1. **Start**: `devkit worktree start <branch> [--existing-branch <ref> --unit <dir>]` checks that no uncommitted conflicts exist, checks that the branch does not already exist (with `--existing-branch`, that it matches its remote and holds the unit), and creates a linked Git worktree at the sibling path `<base>-wt-<branch>`.
2. **Execute**: The agent runs development tasks isolated within the allocated worktree.
3. **Integrate**: after the Host's `devkit workflow envelope check` reports no unresolved question or problem, `devkit integration prepare <branch> --route local` and `devkit integration integrate <branch> --route local` land the branch on the base branch and clean up its worktree and branch.
4. **Finish**: `devkit worktree finish <branch>` cleans up a branch the base already contains (a merged pull request, or a landing whose cleanup stopped); `--merge` refuses with `WORKTREE_MERGE_RETIRED`.

## Post-merge verification runtime

The Host verifies the branch through its runtime, executes approved integration/cleanup, synchronizes dependencies
from landed declarations, and starts fresh commands for bundle sync, generated-artifact regeneration and final
project checks. Regeneration and repair commits precede checks of the resulting target HEAD. The integration
process interprets no new rule imports, receipt schema or workflow content after landing. Proposal acceptance
yields before handoff; the Host invokes handoff only after final verification in a fresh process.
`ADR-post-merge-verification`, `CAP-INT-mcp-services` and `CAP-DLV-delivery-workflows` own these contracts.
