---
name: steer
description: Applies a control to one active adaptive development task. Use only when the user invokes /steer.
---

# Steer the active task

1. Require one of these forms, with nonempty text where shown and no argument otherwise.
   If the verb or argument is invalid, show the forms and leave the task unchanged.

   ```text
   /steer note <idea>
   /steer consider <idea>
   /steer require <constraint>
   /steer redirect <direction>
   /steer converge
   /steer resume
   /steer stop
   ```

2. For `stop`, suspend new product actions immediately while checking attribution.
   Follow only the continuation path in [Resolve the request](../adaptive-dev/SKILL.md#resolve-the-request).
   If no single active adaptive task matches, explain what is missing or incompatible and leave all work untouched.
   For the matched task, run `uv run devkit get-context development` and read `.devkit/managed/development/context/adaptive-dev.md` once per context and after context loss.
3. As the Host, apply the user's verb once through [steering](../adaptive-dev/references/steering.md).
   Keep the existing task, authority and project default.
4. After `stop`, briefly report the interruption and end the turn.
   Otherwise state the effect briefly and continue the [adaptive procedure](../adaptive-dev/SKILL.md#procedure) within the resulting limits.
