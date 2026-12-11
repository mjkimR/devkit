# Moonshot: PROP-essential-package (first turn)

Host status: `native` (Claude Code `moonshot` subagent, no file reads, brief only). The brief gave the goal, the
success outcomes, the hard invariants and size L, with no repository paths, rules or decisions.

## Returned designs (summary of the return)

- **A, two-faced assets plus a dependency-backed split (primary)**: one source per subagent rendering a callee face
  (the contract) and a caller face (a brief summary in the `description` plus an on-demand caller card in an
  `orchestrate`/`spawn-briefs` skill); a test cross-checks the two faces. A new delegation package owns the subagents
  and stance; the documentation package depends on it and keeps its name and bundles, with installed paths
  re-owned in the install ledger instead of deleted and recreated. A workflows package holds the five skills;
  code-sweep includes the maintenance playbook from one source. Skills probe for the managed directory and resolve
  references relative to their own directory. The dotfiles repo becomes a consumer; an unmanaged same-name file is
  never overwritten. Scrub absorbed skills for secrets and personal paths.
- **B, spawn-time brief lint**: a pre-spawn host hook rejects a brief missing required fields (advisory mode
  optional).
- **C, fold delegation into the core CLI package** every consumer installs; workflows as an opt-in bundle there.
- **D, host-neutral capability manifest** rendering skills per host and degrading explicitly.
- **Ideas V1-V7**: a one-line lazy pointer in the stance, structured brief templates, a meta-bundle, a local
  `sync --explain`, playbook-as-skill inversion, a dotfiles drift check, caller-checked return shapes.
- Assumptions it flagged: description visibility on non-Claude hosts, a bundle `requires` edge, a re-attributable
  ownership ledger, unchanged installed paths, a planned global scope.

## Classification against the Planning design

| Divergence | Class | Route |
| --- | --- | --- |
| A: description brief summary | none (same as Option C) | - |
| A: caller card in an on-demand skill | no better (Option D puts it in `essential:orchestrate`) | material |
| A: face cross-check test | no better (no observed drift between descriptions and bodies) | material |
| A: bundle `requires` edge | lacked context (no such key; the Python dependency layers bundles, `CAP-DIST-content-packages` §3) | material |
| A: re-owned installed paths without delete/recreate | better, no rule blocks | Planning decision 7 (one-sync upgrade test) |
| A: separate workflows package | no better (one wheel with two presets meets the same outcomes with one release unit) | material |
| A: code-sweep includes the maintenance playbook | no better (the proposal retires the playbook, leaving one source) | material |
| A: environment probe, self-relative references | none (same as the design) | - |
| A: dotfiles become a consumer, unmanaged files never overwritten | lacked context (global scope is `SPEC-dist-global-scope`; external cutover is outside this repository) | material |
| A: scrub absorbed skills | better, no rule blocks | Planning decision 8 |
| B: spawn-time hook lint | no better (adds a hook surface per host with no evidence of brief failures) | material |
| C: delegation in the core CLI package | rule-forced (`ADR-generic-subagents-in-docs-bundle`: the distribution layer carries no development assets) | question q1 |
| D: capability manifest | no better within size L | material |
| V1-V7 | no better or outside scope (`sync --explain` is devkit-dist, excluded) | material |

divergences 14, raised 1, adopted 2
