---
title: "Handle breaking changes before devkit 1.0.0"
summary: "Read before changing a devkit command, API, schema or stored format in a 0.x release and deciding what migration help users need."
---

# Handle breaking changes before devkit 1.0.0

Subject: release-compatibility
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner chose direct changes before devkit 1.0.0, without compatibility code or a grace period by default, and chose `guides/MIGRATION.md` for any required user steps in the same change.

## Situation

A devkit change affects existing callers or installations while the project release
is below 1.0.0. This choice concerns devkit itself. Projects using it set their own policy.

## Priority

For this personal project, default to changing the interface directly without shims,
legacy aliases or a grace period. Users may need to update their setup manually. There is no bound stated on that effort.
When users must act, put the migration steps in `guides/MIGRATION.md` in the same change.

## Left open

Keep explicit compatibility guarantees, user data protections and release versioning
intact (`ARCH-07-deployment` §1.1). No policy was set for 1.0.0 or later.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Dropping a promised guarantee or accepting data loss exceeds this decision.

## Examples

- Ordinary case. A flag changes in a 0.x release. Give the affected package and
  command, replacement invocation and verification step in the
  [migration guide](../../../../guides/MIGRATION.md).
  Identify affected installations by the changed package or configuration.
  `devkit --version` reports only the installed `devkit-dist` version.
- Boundary case. A format change can strand saved work. Preserve the data and explain
  how to migrate, verify and recover it. A breaking schema, command or API change
  still calls for a minor release (`ARCH-07-deployment` §1.1).
