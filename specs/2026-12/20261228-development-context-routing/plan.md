---
id: PLAN-development-context-routing
spec: SPEC-development-context-routing
---
# Technical plan for `SPEC-development-context-routing`

## 1. Constitution & Invariant Review

No conflicts or ADR changes. The handoff base retains the trial's guidance and clauses.
For each edit read §4 of the spec and the following originals, including their exceptions.

| Criteria | Original scope |
| --- | --- |
| AC-01, AC-06 | `ADR-devkit-deterministic-checks` §4 and global/intent/deterministic-checks Priority. Leave semantic judgment to review. |
| AC-02, AC-06 | `CAP-HARN-agent-guidance#context-first`, `CAP-HARN-agent-guidance#sdd-continuation`, `CAP-HARN-agent-guidance#original-before-edit`, `CAP-HARN-agent-guidance#reuse-of-discovery`. Adaptive context, skill Procedure and extensions steps 1–3 apply per actor and kind. |
| AC-03 | `ADR-project-steering-reading` §4, `CAP-HARN-agent-guidance` rules 39–43 and `CAP-DLV-adaptive-development` rules 89–90. Preserve protected decisions after retirement. |
| AC-04 | `CAP-HARN-agent-guidance` rules 19, 26 and 44, `CAP-DLV-adaptive-development#reuse-decisions`, global/intent/agent-autonomy and global/intent/adaptive-evidence Priority and Left open. Check selected role instructions independently. |
| AC-05 | `ADR-invariant-models` §4 and `CAP-DOCS-invariant-models#expected-result`. Require the named fault and all witnesses. |

## 2. Architecture Overview & Impact

US-1 uses the verification subject in `PROP-development-context-routing-target`.
The invariant owns pending, held and taken, the only state distinctions added.
Compare the expected table and independently encoded delivery transitions by stable case key.
Keep contextual facts as inputs. Test the entire finite domain and a two-action transfer.
`ARCH-04-delivery-strategy` keeps Steering with direction setters.
The model check and TLC belong to the existing runner in `ARCH-05-2-components`.
Architecture search for Steering, context loss, model checks and TLC found no other affected constraint.
No feature edge, live workflow or migration changes.

US-2 uses integration checks over source and a clean wheel consumer.
Use `packages/devkit-development/tests/support/spec_support/bundle_text.py#raw` for rendered structure
and its `flat` for normalized passages. Reuse
`packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py#Consumer`
for installed commands. Keep reviewed passage digests separate from Git scope fingerprints, which
compare working files without case identities. These helpers serve only tests and need no shared marker.
`DESIGN-invariant-model-record` still owns the only check record. Neither its format nor the
operational outcomes in `CAP-DOCS-invariant-models` change. Rerun the checker for model inputs
and review changed delivery or governing spans separately.

## 6. Verification & Test Plan

- AC-01 and AC-06. Run the routing integration tests and the Adaptive installed consumer.
  Compare the same altered passage with and without the reviewed-span check. Check omission,
  contradiction, unlisted assets, missing rendered targets and reflow separately.
- AC-02 through AC-05 and AC-06. Run `uv run devkit docs model check INV-development-context-verification`.
  Compare each witness and fault with the expected name. Capture counts and timings separately from Planning.
- Run lint, types, document rules and `just test-affected --base main --tier all`.
  Reuse results only for unchanged inputs. Review mapped changes again on a combined tree.
