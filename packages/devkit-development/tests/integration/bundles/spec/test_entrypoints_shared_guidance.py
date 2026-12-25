"""Guidance names no retired shared artifact store (`devkit shared put|get|list|sweep`); `devkit shared map` is a code map."""

import re

from spec_support.bundle_text import BUNDLE, raw, text


def test_local_orchestration_names_no_shared_artifacts():
    orchestrate = text("skills/spec-orchestrate/SKILL.md")
    assert not re.search(r"^#+\s*Shared artifacts", raw("skills/spec-orchestrate/SKILL.md"), re.I | re.M)
    assert not re.search(r"\bshared_(?:put|get|list|sweep)\b|\bMCP\b", orchestrate, re.I)
    assert not re.search(
        r"\b(?:integration_(?:integrate|prepare|resume|status)|spec_(?:proposal_report(?:_template)?|plan_accept|handoff))\b"
        r"|native (?:approval|confirmation|form)",
        orchestrate,
        re.I,
    )


def test_spec_bundle_names_no_shared_artifact_command():
    offenders = [
        path.relative_to(BUNDLE).as_posix()
        for path in sorted(BUNDLE.rglob("*"))
        if path.is_file()
        and path.suffix in {".md", ".jinja", ".toml"}
        and re.search(r"devkit shared (?:put|get|list|sweep)\b", path.read_text())
    ]
    assert offenders == []
