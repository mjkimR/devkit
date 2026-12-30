# Where to keep the learning choice

## Evidence at `113d052900904e5d3a21347a11f420072b6d46fd`

Under `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-skillify/`,
`SKILL.md:19–23,27–52` checks matches before creation, rejects an unverified procedure and copies both
Lookup and Review. In `references/reuse.md:3–17,48–75`, Lookup points to Review and passes only read
permissions. Review supplies the destination and write scope after checks. Simply dropping the call
would leave the instruction to review in the generated reference.

`references/setup.md:94–107` checks a fresh invocation with a safe fixture. The setup test in
`bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py:437–453`
exercises the manifest example. It gives no evidence for a developer's proposed procedure.

## Planning comparison

| Option assessed here | Consequence |
| --- | --- |
| Minimal edit to the creator's prompt and review call | Leaves a second instruction in the copied reference that could trigger review despite OFF. |
| Select instructions at creation and keep one local procedure (selected) | A fresh reader sees only the applicable instructions. Changing the choice takes an approved source edit and sync. |
| Store a separate switch | Two representations could disagree. Every reader would have to resolve precedence. |

The user chose one answer per skill and independent use. Keep one copy of the Knowledge criteria in the
creator's source. Pass permissions at each call. Copy the applicable instructions into each repository skill
so the skill has no dependency on the creator. This preserves `global/intent/skill-learning#priority` for
Knowledge while changing when review runs. The invocation and placement decisions remain in force
(`global/intent/essential-skill-invocation#priority` and `global/intent/bundle-placement#priority`).
The request changes neither explicit orchestration nor release policy.
