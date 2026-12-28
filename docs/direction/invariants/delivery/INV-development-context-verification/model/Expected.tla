---- MODULE Expected ----
EXTENDS Cases, FiniteSets
\* unique-classification. This is a positive table, independent of how a
\* workflow queues reads. The remainder of Inputs is explicitly discretionary.
\* CAP-HARN-agent-guidance rules 1, 17, 19, 26, 32-33, 39-44
\* CAP-DLV-adaptive-development rules 87, 89-90; selected role instructions.
S == {"common", "sdd"}
LocalContext == {"common", "adaptive"}
A == LocalContext \cup {"extensions", "first", "second", "routes"}
SD == S \cup {"inventory", "steering"}
AD == A \cup {"inventory", "steering"}
Inputs == SD \cup AD \cup {"docs","instruction","background","playbook","original",
          "reference","shared","studyDoc","studySkill","overlay","role","skill",
          "README","prose","topic","reassess","repository","discovery"}
\* Active direct files. README and free prose have no declaration.
ExpectedTopics(f) ==
    CASE f \in {"empty","absent"} -> {}
      [] f \in {"remove","retire"} -> {"README"}
      [] f = "add" -> {"README","prose","topic"}
      [] OTHER -> {"README","prose"}
Ob(key, base, should, never) ==
    LET must == IF "inventory" \in base THEN base \cup ExpectedTopics(ById(key).fact) ELSE base
    IN
        [id |-> key, required |-> must, recommended |-> should, forbidden |-> never,
         optional |-> Inputs \ (must \cup should \cup never)]
Table == {
    Ob("Direct", S, {}, {}),
    Ob("Skill", S \cup {"skill","docs","instruction","background"}, {}, {}),
    Ob("Plain", S \cup {"skill","docs","instruction"}, {}, {}),
    Ob("Playbook", S \cup {"playbook"}, {}, {}),
    Ob("Delegate", S \cup {"role"}, {}, {}),
    Ob("Nested", S \cup {"role"}, {}, {}),
    Ob("Resume", S \cup {"original"}, {}, {}),
    Ob("Typo", S, {}, {}),
    Ob("Planning", SD \cup {"skill"}, {}, {}),
    Ob("Again", SD \cup {"skill"}, {}, {}),
    Ob("Design", SD, {}, {}),
    Ob("Scout", S \cup {"role"}, {}, {}),
    Ob("Brief", {}, {}, Inputs),
    Ob("Function", S \cup {"skill","shared"}, {}, {}),
    Ob("Write", S \cup {"shared"}, {}, {}),
    Ob("Experiment", S \cup {"role","reference"}, {}, {}),
    Ob("Clear", S, {}, {}),
    Ob("Known", S, {}, {}),
    Ob("Adaptive", A \cup {"skill"}, {}, {}),
    Ob("Study", A \cup {"skill","studyDoc"}, {}, {}),
    Ob("StudySkill", A \cup {"skill","studySkill"}, {}, {}),
    Ob("Outcome", AD \cup {"skill"}, {}, {}),
    Ob("Choice", AD \cup {"skill"}, {}, {}),
    Ob("First", AD \cup {"skill"}, {}, {}),
    Ob("Reopen", AD \cup {"skill"}, {}, {}),
    Ob("Settled", A \cup {"skill"}, {}, {}),
    Ob("Read", A \cup {"skill"}, {"shared"}, {}),
    Ob("Skip", A \cup {"skill"}, {"shared"}, {}),
    Ob("Planner", LocalContext \cup {"role","overlay","shared"}, {}, {}),
    Ob("Implementer", LocalContext \cup {"role","overlay","shared"}, {}, {}),
    Ob("Bound", LocalContext \cup {"role","shared"}, {}, {}),
    Ob("Unbound", LocalContext \cup {"role"}, {"shared"}, {}),
    Ob("Local", LocalContext \cup {"role","reference"}, {}, {}),
    Ob("Research", A \cup {"skill","reference"}, {}, {}),
    Ob("Evidence", A \cup {"skill"}, {}, {}),
    Ob("Repair", SD \cup {"role"}, {}, {}),
    Ob("Handoff", LocalContext \cup {"role","inventory","steering"}, {}, {}),
    Ob("Loss", AD, {}, {}),
    Ob("MissingTask", S, {}, {}),
    Ob("Mismatch", A, {}, {}),
    Ob("Ambiguous", S, {}, {}),
    Ob("Reuse", SD, {}, {}),
    Ob("Added", AD \cup {"skill"}, {}, {}),
    Ob("Edited", SD, {}, {}),
    Ob("Removed", AD \cup {"skill"}, {}, {}),
    Ob("Retired", SD, {}, {}),
    Ob("Uncertain", AD \cup {"skill"}, {}, {}),
    Ob("Absent", SD, {}, {}),
    Ob("Empty", AD \cup {"skill"}, {}, {}),
    Ob("Unsafe", SD, {}, {}),
    Ob("Blocked", AD \cup {"skill"}, {}, {}),
    Ob("Baseline", LocalContext \cup {"playbook"}, {}, {}),
    Ob("NestedLoss", S \cup {"role"}, {}, {}),
    Ob("AdaptiveStart", A \cup {"skill","reference"}, {}, {}),
    Ob("SddDelegation", S \cup {"reference"}, {}, {}),
    Ob("Unavailable", SD, {}, {})
}
Rows(k) == {r \in Table : r.id = k}
Unique ==
    /\ {r.id : r \in Table} = {c.id : c \in Scenarios}
    /\ \A c \in Scenarios :
        /\ Cardinality(Rows(c.id)) = 1
        /\ \A r \in Rows(c.id) :
            /\ r.required \cup r.recommended \cup r.forbidden \cup r.optional = Inputs
            /\ r.required \cap (r.recommended \cup r.forbidden) = {}
            /\ r.recommended \cap r.forbidden = {}
Policy(k) == CHOOSE r \in Rows(k) : TRUE
====
