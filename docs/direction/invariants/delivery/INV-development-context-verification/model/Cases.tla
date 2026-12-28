---- MODULE Cases ----
EXTENDS Naturals, Sequences
\* Each row fixes an admissible actor/entry/action/fact tuple. Environment
\* (explicit selector or inheritance, default) is enumerated separately.
Case(k, mode, role, entry, action, fact) ==
    [id |-> k, mode |-> mode, role |-> role, entry |-> entry, action |-> action, fact |-> fact]
Scenarios == {
    Case("Direct", "s", "host", "direct", "routine", "none"),
    Case("Skill", "s", "host", "skill", "author", "background"),
    Case("Plain", "s", "host", "skill", "author", "plain"),
    Case("Playbook", "s", "host", "playbook", "perform", "selected"),
    Case("Delegate", "s", "worker", "delegate", "build", "settled"),
    Case("Nested", "s", "reviewer", "nested", "review", "settled"),
    Case("Resume", "s", "developer", "resume", "reproduce", "verified"),
    Case("Typo", "s", "developer", "resume", "typo", "verified"),
    Case("Planning", "s", "planner", "skill", "plan", "turn"),
    Case("Again", "s", "planner", "skill", "plan", "nextTurn"),
    Case("Design", "s", "developer", "direct", "frame", "new"),
    Case("Scout", "s", "scout", "delegate", "collect", "early"),
    Case("Brief", "s", "moonshot", "delegate", "propose", "isolated"),
    Case("Function", "s", "planner", "skill", "partition", "function"),
    Case("Write", "s", "developer", "direct", "write", "function"),
    Case("Experiment", "s", "worker", "delegate", "trial", "uncertain"),
    Case("Clear", "s", "host", "direct", "implement", "clear"),
    Case("Known", "s", "host", "direct", "test", "sufficient"),
    Case("Adaptive", "a", "host", "skill", "product", "routine"),
    Case("Study", "a", "host", "skill", "study", "document"),
    Case("StudySkill", "a", "host", "skill", "study", "skill"),
    Case("Outcome", "a", "host", "skill", "success", "delegated"),
    Case("Choice", "a", "host", "skill", "frame", "delegated"),
    Case("First", "a", "host", "skill", "chooseTrial", "delegated"),
    Case("Reopen", "a", "host", "skill", "frame", "routine"),
    Case("Settled", "a", "host", "skill", "implement", "settled"),
    Case("Read", "a", "host", "skill", "write", "voluntary"),
    Case("Skip", "a", "host", "skill", "write", "omit"),
    Case("Planner", "a", "planner", "delegate", "partition", "helper"),
    Case("Implementer", "a", "implementer", "nested", "write", "helper"),
    Case("Bound", "a", "worker", "delegate", "write", "assigned"),
    Case("Unbound", "a", "worker", "delegate", "write", "free"),
    Case("Local", "a", "worker", "delegate", "trial", "local"),
    Case("Research", "a", "host", "skill", "delegateTrial", "uncertain"),
    Case("Evidence", "a", "host", "skill", "test", "sufficient"),
    Case("Repair", "s", "developer", "resume", "repair", "combined"),
    Case("Handoff", "a", "worker", "resume", "repair", "combined"),
    Case("Loss", "a", "host", "resume", "frame", "loss"),
    Case("MissingTask", "s", "host", "resume", "implement", "missing"),
    Case("Mismatch", "a", "host", "resume", "implement", "mismatch"),
    Case("Ambiguous", "s", "host", "resume", "implement", "ambiguous"),
    Case("Reuse", "s", "host", "direct", "frame", "unchanged"),
    Case("Added", "a", "host", "skill", "frame", "add"),
    Case("Edited", "s", "host", "direct", "frame", "edit"),
    Case("Removed", "a", "host", "skill", "frame", "remove"),
    Case("Retired", "s", "host", "direct", "frame", "retire"),
    Case("Uncertain", "a", "host", "skill", "frame", "uncertainFreshness"),
    Case("Absent", "s", "host", "direct", "frame", "absent"),
    Case("Empty", "a", "host", "skill", "frame", "empty"),
    Case("Unsafe", "s", "host", "direct", "frame", "symlink"),
    Case("Blocked", "a", "host", "skill", "frame", "incomplete"),
    Case("Baseline", "a", "host", "playbook", "perform", "selected"),
    Case("NestedLoss", "s", "reviewer", "nested", "review", "loss"),
    Case("AdaptiveStart", "a", "host", "skill", "trial", "uncertain"),
    Case("SddDelegation", "s", "host", "direct", "delegateTrial", "uncertain"),
    Case("Unavailable", "s", "host", "direct", "frame", "inaccessible")
}
ById(k) == CHOOSE c \in Scenarios : c.id = k
\* Test inputs only: the first action in a two-action history.
Prior(c) ==
    CASE c.id = "NestedLoss" -> "Nested"
      [] c.id \in {"Study","StudySkill","Reopen","Loss"} -> "Adaptive"
      [] c.id \in {"Delegate","Resume","Typo"} -> "Direct"
      [] c.id = "Again" -> "Planning"
      [] c.id \in {"Repair","Reuse","Edited","Retired"} -> "Design"
      [] c.id \in {"Handoff","Added","Removed","Uncertain"} -> "Choice"
      [] OTHER -> c.id
Other(m) == IF m = "s" THEN "a" ELSE "s"
====
