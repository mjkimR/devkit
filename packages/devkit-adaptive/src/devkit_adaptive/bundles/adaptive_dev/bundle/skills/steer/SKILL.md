---
name: steer
description: Apply an explicit /steer control to one active adaptive development task. Use only when the user invokes /steer.
---

# Steer the active task

1. Accept one of these forms. Require nonempty text where shown and no argument otherwise.
   On missing or unknown input, show the valid forms and leave the task unchanged.

   ```text
   /steer note <idea>
   /steer consider <idea>
   /steer require <constraint>
   /steer redirect <direction>
   /steer converge
   /steer resume
   /steer stop
   ```

2. Read [Resolve the request](../adaptive-dev/SKILL.md#resolve-the-request) and use only its continuation path.
   For `stop`, suspend new product actions immediately while checking attribution.
   If no single active adaptive task matches, explain what is missing or incompatible and leave all work untouched.
3. As the Host, apply the user's verb once through [steering](../adaptive-dev/references/steering.md).
   Keep the existing task, authority and project default.
4. Briefly state the effect and continue the adaptive procedure within the resulting limits.
   After `stop`, report the interruption and end the turn.
