---
sources:
  ARCH-08-1-agent-output: 35a38a8e1b109cc0767ef01b1f5c0f1af72f7af3
  CAP-ADV-agent-advisory-protocol: 75a35cb5d91962b4b596ef94e91d194a924af6ef
title: Advisories
---

# Advisories

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

An agent advisory tells the caller what happened and how to respond. Match the code in the headline. The message can change.

## Read the result

| Headline | What it means | Response |
| --- | --- | --- |
| `[ERROR]` | A check failed or the operation could not run | Follow the mode in `[ACTION]` |
| `[WARN]` | The operation succeeded with a warning | `CONTINUE` and tell the user. With `--strict` a warning can change exit `0` to `1` |
| `[NOTICE]` | The operation succeeded with information worth sharing | `NOTE`. A brief notice without a fix can omit its directive |

`[TARGET]` identifies the input, `[FIX]` gives a remedy and `[REPORT]` conveys what the user needs to know. `-q` hides notices in text mode. Use `-v` for diagnostic logs.

## Decide what to do

| Error mode | Next step |
| --- | --- |
| `INPUT_ERROR` | Correct the input before running again. A failed test in a commit belongs here |
| `AUTO` | Run the supplied fix once, retry once and stop |
| `BLOCKED` | Report the policy refusal and stop |
| `INTERACTION` | Ask the user before applying the suggested fix |
| `MAINTENANCE` | Report the tool defect for separate repair |
| `HALT` | Report the state left behind and stop without manual recovery |
| `DEFER` | Report why the operation did not run and when to try again |

For example, a failed check on your edit calls for correcting the edit. A protected branch requires a policy decision. The mere presence of `[FIX]` grants no permission to run it.

## Use advisories in your own tool

The [CLI toolkit](cli.md) renders a failure as `{"error": {...}}` in JSON mode. Read the stable `code` and the nested `advisory`. Successful results can include warnings and notices under `notices`.

In Python, raise an error from `devkit.advisory` and return warnings and notices with the result. The library derives the mode from the error fields. The `advisory:python` preset adds the Python guide and `RULE-advisory-unique-code` to detect unrelated exception classes sharing a code.

## Sources

- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-08-1-agent-output.md)
- [CAP-ADV-agent-advisory-protocol](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md)
- [Advisory reference](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/reference/development/reference/advisory.md)
