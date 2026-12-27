---
id: ADR-research-delivery
title: "Keep research tied to the requested deliverable"
summary: "For bounded research, we check the requested output and let users submit and return cloud requests to preserve control over disclosure, accepting manual handoff and partial results."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-deliverable-driven-research
  - ADR-user-mediated-cloud-research
---

# [ADR-research-delivery] Keep research tied to the requested deliverable

## 1. Context & Problem Statement

A bounded research team can produce supported findings while missing the artifact the user needs or imposing
unwanted follow-up work. Repeating all investigator searches also duplicates work without necessarily addressing
the consequential evidence gap. `MAT-agent-team-design-pilot` records these operational observations without a
comparative performance claim.

A transient cloud prompt loses the pending question across sessions. Provider execution also carries account and
disclosure choices outside the team's research authority.

## 2. Decision Drivers

- Deliver the requested practical output under the user's stated constraints.
- Preserve factual qualification, source provenance and actual access restrictions.
- Keep coordination and follow-up proportionate to a bounded question.
- Retain opt-in roles and existing distribution/runtime boundaries.

- Make a user-returned cloud report useful inside an existing bounded investigation.
- Keep outbound content inspectable and distinguish prompt preparation from actual execution.
- Resume pending work without transient files or a second retained artifact registry.
- Preserve selective verification and optional roles in the local research workflow.
- Avoid an execution runtime, credential handling or provider-specific dependencies.

## 3. Considered Options

### Keep research oriented to the requested deliverable (ADR-deliverable-driven-research)

- Keep factual validation and generic research synthesis: simple, but it leaves output fit and unwanted
  prerequisites implicit.
- Add a mandatory critic and effectiveness comparison: explicit checks, but it adds cost even when a small
  request can finish inline and conflicts with a declined validation program.
- Use deliverable-driven assignments and a coordinator-owned usefulness check with selective verification:
  addresses output fit while retaining judgment about consequential source gaps.

### Keep cloud research user mediated and resumable (ADR-user-mediated-cloud-research)

- Keep the generic brief alone: no instruction growth, but request association and pending-result resume stay implicit.
- Use user-mediated prompts and intake in the existing material: one explicit round trip with manual transfer and
  review limits; selected because it addresses the missing behavior without runtime machinery.
- Submit through browser/API adapters: less manual transfer in some hosts, but requires external execution,
  disclosure, account and cost decisions beyond this scope.

## 4. Decision Outcome

### Research assignments

- Choose deliverable-driven assignments and coordinator-owned checks because they make output fit visible
  without adding a required role or experiment. (ADR-deliverable-driven-research)
- The run brief names the requested deliverable, intended use, known constraints and stop condition; assignments
  identify their contribution. (ADR-deliverable-driven-research) → `CAP-DLV-deep-research#deliverable-framing`
- The coordinator checks requested artifacts, intended next action and unnecessary prerequisites before
  retention; an optional critic receives these criteria when relevant. (ADR-deliverable-driven-research) →
  `CAP-DLV-deep-research#usefulness`
- Source reopening targets consequential gaps, conflicts or suspect support rather than repeating every
  investigation. (ADR-deliverable-driven-research) → `CAP-DLV-deep-research#selective-verification`
- An ordinary retrieval failure permits bounded authorized recovery; definite refusal or ambiguous authorization
  stops access to that resource. (ADR-deliverable-driven-research) → `CAP-DLV-deep-research#retrieval-recovery`,
  `CAP-DLV-deep-research#access-refusal`, and `CAP-DLV-deep-research#recovery-provenance`
- Declined comparative validation is not an adoption prerequisite; uncertain benefits remain explicit.
  (ADR-deliverable-driven-research) → `CAP-DLV-deep-research#proportionate-follow-up`
- These clauses refine research operation; they replace no earlier ADR decision and change no material
  immutability, citation, implementation, Git or publication authority. (ADR-deliverable-driven-research)

### Cloud handoff

- Choose user-mediated request/intake because the reusable contract is request identity, evidence handling and
  resume. (ADR-user-mediated-cloud-research)
- A cloud request contains a self-contained inspected prompt and label/revision; the user chooses and submits
  it. Preparation carries no claim of submission or execution. (ADR-user-mediated-cloud-research) →
  `CAP-DLV-deep-research` cloud request rules
- Outbound content is inspectable, omits secrets and unnecessary private context, and names selected
  attachments; no automatic upload or application execution is introduced. (ADR-user-mediated-cloud-research) →
  `CAP-DLV-deep-research` cloud disclosure rules
- The coordinator matches readable returned evidence to its request, treats report content as source data and
  incorporates selectively inspected support with explicit limits. (ADR-user-mediated-cloud-research) →
  `CAP-DLV-deep-research` cloud intake rules
- A pause preserves the exact safe request, revision, disposition and remaining question in the existing partial
  material, without transient-only required input or silent resubmission. (ADR-user-mediated-cloud-research) →
  `CAP-DLV-deep-research` cloud resume rules
- These are additive request/intake clauses. No accepted ADR, complete-material immutability, research
  authority, explicit invocation, Git or citation decision is replaced. (ADR-user-mediated-cloud-research)

## 5. Consequences

- A practical-reference request can yield useful repo/file guidance in its first retained answer.
- Useful criticism remains available without requiring another agent on every run.
- The coordinator still judges source sufficiency; selective verification can miss a weak claim, so decisive gaps
  remain grounds for a targeted source check or an explicit unverified statement.
- Recovery consumes the original research bound. Missing coverage remains visible when that bound ends.
- Revisit a specific wording defect when ordinary use exposes it; no benefit-validation program is required.

- A later user-named partial material can resume a pending request without a provider registry.
- Users manually submit and return reports; inaccessible reports and citations can leave the result partial.
- Provider labels are informational; account access, product parity and output quality are not guaranteed.
- Existing local-only research requires no additional cloud form, account or role.
- A concrete manual-transfer burden can motivate separate intake for execution integration; none is committed here.

## 6. Confirmation

Check deployment and retention boundaries in
`bundles/devkit-catalog/tests/integration/bundles/test_deep_research.py` and
`bundles/devkit-catalog/tests/e2e/bundles/deep_research/test_installed_consumer.py`. Review only for usefulness,
disclosure, source handling, selective verification and resume. No provider submission or comparative experiment
is required.
