# Shared policy evidence and Planning comparison

Snapshot `ae57e36d1fd5e7a56c1ed45ac41176a9b7a2b15d`. The sole change since
`e70ed145874c54c24132b2623e8e02bf220353a3` is the Planning status. See historical Git `64b8097cee7fcdb0b1a74f5572440c4fff78b9e2:docs/proposals/PROP-task-approach-policy/envelopes/scout-01.yaml`.

## Inbound review

`devkit docs refs <ID> --direction in -n 0` returned 143 rows for `CAP-DIST-sync-and-transactions`
and 46 for `ADR-adaptive-development-and-research`. The following are the policy-sensitive locations
for the challenger. Counts describe this snapshot only.

| Owner and location | What could break |
| --- | --- |
| `CAP-DIST-sync-and-transactions` § Shared development approach, lines 669–686. `ADR-adaptive-development-and-research` §4, lines 222–240 | Treating a task as config would change the reported project source and the committed-snapshot contract. The proposal partially supersedes only the equation of project and task approach. |
| `CAP-DLV-project-policy` lines 307–317, `CAP-HARN-agent-guidance` lines 55–66, 210–212 and 294–301, `CAP-DLV-delivery-workflows` line 668 | The pointer, router and SDD mutation guards currently use project policy. Keep their behavior until `SPEC-sdd-task-entry` updates them together, including the harness rules. |
| `CAP-DLV-adaptive-development` lines 81–83, 129–135 | The current entry stops under SDD. Its own adoption of the result belongs to `SPEC-adaptive-task-entry`. The mutable product context alone cannot identify a task. |
| `CAP-DLV-sdd-baseline-adoption` lines 39–57 and 83–84, `CAP-DLV-deep-research` lines 57–60 | A task selection neither activates a project nor applies an approach gate to research. |
| `ADR-adaptive-development-and-research` lines 19–23, `ARCH-07-deployment` lines 233–240 | Preserve existing partial supersessions, the devkit-adaptive wheel and separate installation. |

Both consumer proposals were drafts. No corresponding local or remote-tracking Development branches appeared
in `git branch -a --list`. Their order relative to each other does not affect the shared result.

## Source checks

- `packages/devkit-dist/src/devkit_dist/features/project/models/development.py:15-33` validates the two values.
  `packages/devkit-dist/src/devkit_dist/features/project/repositories/local_config.py:129-163` composes
  effective configuration. Use this path for checkout validation, since
  `packages/devkit-dist/src/devkit_dist/features/project/repositories/development.py:9-10` reads shared only.
  `packages/devkit-dist/tests/integration/features/project/test_development.py:11-48` exercises defaults,
  invalid values and the local prohibition. The checkout reported `sdd` from `default`.
- `packages/devkit-dist/src/devkit_dist/features/distribution/cli/configuration.py:19-33` shows the existing
  JSON-only boundary. `.devkit/architecture.toml:26-43` admits distribution → project. Keep this edge.
- `packages/devkit-spec/src/devkit_spec/features/policy/services/lifecycle.py:6-15`,
  `packages/devkit-spec/src/devkit_spec/features/delivery/usecases/attach.py:27,59` and
  `packages/devkit-spec/src/devkit_spec/features/governance/services/applicability.py:37-59` illustrate why
  changing the old API would silently migrate callers. The policy digest in
  `packages/devkit-agt/src/devkit_agt/features/integration/services/providers.py:69-70` must retain its
  committed-config meaning.

## Planning alternatives evaluated by the worker

| Option | Immediate cost | Recurring cost, reversibility and failure case |
| --- | --- | --- |
| Minimal change. Forward an approach flag and use the existing project result when omitted. | One flag per consumer. | Each caller reimplements precedence. Dropping a flag after a default change silently switches an inherited task. Replacing a shipped flag affects external callers. |
| Reuse existing records. Derive the choice from a Unit or a product file. | Add two readers. | No identity before Unit creation or for session work. The same product facts can outlive multiple requests. Coupling dist to those formats makes each change cross-package. |
| Target structure. One shared resolver with explicit task evidence. | One public request and result, plus Host propagation. | Callers preserve a small value. Changing its format affects callers, but requires no project migration. Missing evidence blocks continuation. |

The deciding requirements are isolation, continuity without a Unit and one resolution policy. Only the target
structure satisfies all three. The two consumer drafts demonstrate the cost of duplicate precedence rules.
The public interface needs compatibility tests before release. No execution claim depends on an unbuilt resolver.
