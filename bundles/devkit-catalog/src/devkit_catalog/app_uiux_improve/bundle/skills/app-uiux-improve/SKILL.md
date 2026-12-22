---
name: app-uiux-improve
description: "Improves the UI and user flows of software interfaces (web and desktop apps, dashboards, admin tools, settings, responsive views) and verifies the changed build. Use only when the user explicitly invokes it."
---

# Software interface UI/UX improvement

Run only when the user explicitly invokes this entry.
Improve the software interface and experience serving the supplied user goal: web and desktop applications,
dashboards, admin tools, settings and responsive views. If the request targets slide decks, game loops or media
production, say that this entry does not cover them and stop. Choose flow, interaction and visual work by the
request. A review-only request ends with findings and no product edits.

## Boundaries

- Follow the route the user approved for this task: the outside-workflow procedure or the consumer workflow.
- Keep the configured development approach unchanged; selection or invocation alone changes no workflow policy.
- This skill, its local roles and a delegated Impeccable session grant no commit, integration or publication permission.
- Preserve supplied product and design-system constraints unless the user authorizes changing them.
- On both routes and either track, keep product constraints and host permissions; if a host denies an operation,
  stop it without another access route.
- Keep roles optional and local; load only selected role bodies for concrete assignments. Role instructions are
  behavioral guidance, not native permission or filesystem isolation.
- Load or invoke Impeccable only after the user selects it for this request; without that selection, work inline.
  Asking whether to use it selects nothing.
- Read the project's OOUX documents (glossary, object register, UX documents) only where they exist, and edit none
  of them in this run; report the ones a change makes stale.
- Install Impeccable, add ignore entries, remove Impeccable output or change `PRODUCT.md` or `DESIGN.md` only on the
  user's request, not on your own initiative.
- Do not require a fixed cast, alternative count, numeric score, exhaustive audit or comparative-effectiveness experiment.

## Procedure

1. Settle the request and route.
   - Recover the target, intended user outcome, relevant artifacts and hard constraints from context; ask only for
     missing information that changes the work.
   - For a broad request, choose a bounded initial focus and explain how it serves the goal. A focus such as color
     first orders work; only user-stated constraints or explicit deferrals become non-goals.
   - For UI work, if the request does not say whether to use Impeccable, ask in this first question round
     whether to use it and say whether it appears installed. Include review-only and small requests.
     Skip the track question for setup or cleanup alone, or when the request or an exact prior instruction already decides.
   - For implementation or requested setup/cleanup, announce: this procedure runs outside the repository's
     development workflow and its process guidelines. Obtain explicit approval for this task or follow the consumer
     workflow the user chooses, before product edits or write-capable delegation. Silence selects no route and no
     Impeccable track. A review-only request needs no route approval.
   - Reuse an exact route instruction already given; do not ask twice. Without an answer or approval channel,
     preserve useful read-only inspection and wait before dependent edits.
   - If the user chose the consumer workflow, complete its steps that precede implementation before product edits,
     requested setup or cleanup, or any delegation, including read-only roles. Use the resulting branch, worktree
     and required records. On the approved outside-workflow route, proceed without creating workflow-specific records.
   - If the user asks you to install Impeccable, add ignore entries, remove Impeccable output or add the
     `PRODUCT.md` reference section, read `references/impeccable-session.md` before acting. Follow its project-file
     rules under the selected route and host approvals. Setup or cleanup alone never selects the Impeccable track.
   - Read `references/context-links.md` before requested tracked-context linking or when inspecting context links.
   - Complete requested setup before dependent work. Schedule requested cleanup at the requested point, by default
     after the last use and before reporting. For setup or cleanup alone, perform only the requested actions,
     verify and report their effects and stop.

   Done when the route and prerequisites are settled for changes. Pure review stays read-only.

2. Inspect the current interface and representative task path in the local branch build when executable; retain
   the baseline task, data and capture method before edits. A deployed environment supplies at most a baseline.
   If live service use is costly or shared, use a repeatable mocked backend against that branch build; name
   screenshot-, code- or text-only coverage when interaction cannot be checked.
3. Frame in proportion to the request. Read `references/design-guidance.md` when framing or choosing the design
   direction.
   - If the request is a local change (one component, one state, copy or spacing), proceed without an ORCA pass.
   - If the request adds, merges or reorders views or flows, first name the affected objects, their relationships,
     the CTAs on each object and the attributes each view shows, with empty, loading, error and populated states.
   - Frame the objects the request touches, not the whole product.
4. Choose the track from the step 1 answer. Work inline by default.
   - Read `references/impeccable-session.md` before delegating to Impeccable.
   - Read `references/impeccable-limits.md` when preparing an Impeccable brief or handling detector, autonomy-probe
     or audit-persistence limits.
   - For review-only work, use the framing as a lens. If the user selected Impeccable, run its read-only audit
     only when the host and command can prevent all writes, including audit persistence. Check the return
     against the recorded base. If unavailable or unverified, review inline and report the coverage gap.
     Complete separately authorized cleanup before reporting. Return findings and limits with no product edits.
     Stop before implementation.
   - For design-only work, keep delegation read-only. If the selected Impeccable command requires writes,
     report the limitation and use only the authorized design inputs.
   - On either track, read `references/orchestration.md` before delegating to a local role.
     Assign designer, unconventional-designer, reference-researcher or critic work when it can change the
     direction. Preserve independent first passes until their returns arrive.
5. Synthesize a coherent direction from the inspected artifacts and actual returns, with alternatives when the
   choice matters. Preserve a useful unusual mechanism and its tradeoff instead of averaging suggestions into a
   feature list. Resolve routine design choices within scope; raise product or scope choices to the user.
   - For design-only work, finish separately authorized cleanup and deliver the requested design artifact to
     its authorized destination or in conversation. Stop before implementation or product edits.
6. If the selected workflow requires a screen draft, draft it there before coding. Update the draft first if the
   direction changed.
7. Apply requested changes through the selected route, on the selected track.
   - Inline: implement the changes yourself.
   - Impeccable: write the brief, route the command and make no product edits until the session returns; then accept
     its changes against the recorded base as `references/impeccable-session.md` directs. For interactive work, relay
     every user-confirmed answer through the same child only after native loading, continuation and required nested
     capabilities are observed; otherwise use the user-operated session.
   - If an approval or tool is missing, preserve useful work and name that blocker.
   - Before a new surface or behavior beyond the approved goal, or a change to a user constraint, obtain a new user
     decision. An in-goal file addition or implementation choice alone is not scope growth; pause only dependent work.
8. Repeat the same representative task and data against the changed local branch build before and after, retaining
   a re-runnable capture method. Label mocked coverage as mocked, not an end-to-end check, and name missing live
   coverage. Inspect representative interactions: relevant layout states, feedback and recovery,
   keyboard/focus and responsive behavior as the change requires. Apply the baseline craft checks in
   `references/design-guidance.md` and run the project's applicable checks; fix exposed defects and recheck. If
   critique can improve the result, use one bounded critique/refinement pass; stop without a score or consensus quota.
   The bundle adds no mandatory independent UX or code review; keep every review required by the selected consumer
   workflow. Otherwise recommend a useful optional check when structure or implementation warrants it and report
   whether it ran.
9. Finish any scheduled cleanup. Report the selected route, applied improvement, why it serves the user goal,
   before/after interface verification, applicable project checks, what was actually checked and material limits,
   including missing or declined optional checks.
   Name each stale consumer OOUX or UX document, its affected statement and a concrete separate follow-up
   through the documentation process where present, or a separate documentation task otherwise; edit none and
   create no follow-up record without a separate request.
   On the Impeccable track, also make the reports that `references/impeccable-session.md` "Accept the return" and
   "Project files and user requests" require.
   Before Git effects, reuse current authority for the exact task effects. If authority is missing, present the
   verified result and ask once for the named remaining commit, integration or publication effects before acting;
   route approval alone grants none. Honor a requested output destination; otherwise report in conversation.
   Product artifacts follow project ownership.

## Completion

- A normal improvement request finishes with the changed interface or flow and its verification status, selected route,
  stale-document follow-up and any remaining unauthorized Git effects.
- A narrower request finishes with its requested findings or design artifact.
- A blocked request names the unresolved choice, artifact, workflow requirement or tool and keeps useful partial work.
- A delegated request finishes after you accepted or reported every change the session made.
- Separate observed behavior, design inference and unavailable coverage; claim no measured UX quality or team superiority.
