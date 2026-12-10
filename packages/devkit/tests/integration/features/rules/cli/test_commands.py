from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from devkit_agt.features.rules.cli import cli
from devkit_agt.features.rules.models.contracts import Phase
from devkit_agt.features.rules.services.registry import default_rule_registry
from testsupport.rules import digests, write_receipt

# The built-in rules a linter run evaluates in a workspace without rule assets.
BUILTIN_LINTER_RULES = sorted(r.id for r in default_rule_registry().get_all() if r.phase is Phase.LINTER)


def test_cli_help() -> None:
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Agent-managed rule engine" in result.output


def test_cli_removed_context_command_is_unknown() -> None:
    runner = CliRunner()
    removed = runner.invoke(cli, ["context", "README.md"])
    assert removed.exit_code == 2 and "No such command 'context'" in removed.stderr
    listed = runner.invoke(cli, ["--help"])
    commands = {line.split()[0] for line in listed.stdout.split("Commands:")[1].splitlines() if line.strip()}
    assert commands == {"check", "explain", "fix"}
    # The authoring commands stay registered and callable, hidden from the group help.
    for name in ("phases", "test"):
        assert runner.invoke(cli, [name, "--help"]).exit_code == 0


def test_cli_rules_check_clean(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(cli, ["check", "--workspace-root", str(tmp_path)])
    assert result.exit_code == 0
    assert result.output == (
        f"[SUMMARY: errors=0 warnings=0 infos=0 notices=0 fixed=0 rules={len(BUILTIN_LINTER_RULES)}]\n"
        "[OK: no error-severity violation remains]\n"
    )


def test_cli_rules_check_reports_a_run_without_active_rules(tmp_path: Path) -> None:
    """A pass that evaluated no rule says so: rules=0 on the summary and a notice, not a bare OK."""
    _write_config(
        tmp_path, "[rules.phase_overrides]\n" + "".join(f'{rule} = "hygiene"\n' for rule in BUILTIN_LINTER_RULES)
    )
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert result.stdout == (
        "[SUMMARY: errors=0 warnings=0 infos=0 notices=0 fixed=0 rules=0]\n[OK: no error-severity violation remains]\n"
    )
    assert "[NOTICE] (RULES_NONE_ACTIVE)" in result.stderr
    as_json = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--format", "json"])
    assert [n["code"] for n in json.loads(as_json.stdout)["notices"]] == ["RULES_NONE_ACTIVE"]


def test_cli_rules_check_json_output(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "index.md").write_text("[missing](nowhere.md)\n", encoding="utf-8")

    runner = CliRunner()
    result = runner.invoke(cli, ["check", "--workspace-root", str(tmp_path), "--format", "json"])
    assert result.exit_code == 1  # Fails due to violation

    data = json.loads(result.stdout)
    assert (
        set(data) == {"violations", "errors", "notices", "summary"} and data["errors"] == [] and data["notices"] == []
    )
    assert len(data["violations"]) >= 1
    assert data["violations"][0]["rule_id"] == "RULE-markdown-link"
    # The guide the [VIOLATION: ...] line cites travels in JSON too.
    assert data["violations"][0]["guide"].endswith("rules/services/builtins/markdown_link/guide.md")
    text = runner.invoke(cli, ["check", "--workspace-root", str(tmp_path)]).stdout
    assert f"guide={data['violations'][0]['guide']}]" in text


def _fixable_link_workspace(tmp_path: Path) -> Path:
    docs = tmp_path / "docs"
    (docs / "guides").mkdir(parents=True)
    (docs / "guides" / "setup.md").write_text("# Setup\n", encoding="utf-8")
    source = docs / "index.md"
    source.write_text("[setup](wrong/setup.md)\n", encoding="utf-8")
    return source


def test_cli_rules_fix(tmp_path: Path) -> None:
    source = _fixable_link_workspace(tmp_path)

    runner = CliRunner()
    result = runner.invoke(cli, ["fix", "--workspace-root", str(tmp_path)])
    assert result.exit_code == 0
    assert "status=fixed" in result.output and "[OK: " in result.output
    assert source.read_text(encoding="utf-8") == "[setup](guides/setup.md)\n"


def test_cli_plugin_failure_preserves_json_and_fails(tmp_path: Path) -> None:
    rules = tmp_path / "rules"
    rules.mkdir()
    (rules / "broken").mkdir()
    (rules / "broken/broken.py").write_text('raise RuntimeError("broken plugin")\n')
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--rules-dir", str(rules), "--format", "json"])
    assert result.exit_code == 2
    data = json.loads(result.stdout)  # one object: the (empty) findings and the load problem
    assert data["violations"] == [] and [e["code"] for e in data["errors"]] == ["RULES_LOAD_FAILED"]
    assert "broken plugin" in data["errors"][0]["message"]
    assert result.stderr == ""  # the JSON result carries the problem
    as_text = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--rules-dir", str(rules)])
    assert as_text.exit_code == 2 and "(RULES_LOAD_FAILED)" in as_text.stderr and "broken plugin" in as_text.stderr
    assert "[OK: " not in result.stdout


def test_cli_malformed_frontmatter_elsewhere_neither_blocks_nor_gets_rewritten(tmp_path: Path) -> None:
    # The link rule needs only the basename index; a malformed document is left alone.
    source = _fixable_link_workspace(tmp_path)
    doc = tmp_path / "docs" / "invalid.md"
    original = "---\nid: [invalid\n---\n# Keep this content\n"
    doc.write_text(original)
    result = CliRunner().invoke(cli, ["fix", "-w", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert doc.read_text() == original
    assert source.read_text(encoding="utf-8") == "[setup](guides/setup.md)\n"


def test_cli_dry_run_does_not_modify_file(tmp_path: Path) -> None:
    source = _fixable_link_workspace(tmp_path)
    original = source.read_text(encoding="utf-8")
    result = CliRunner().invoke(cli, ["fix", "-w", str(tmp_path), "--dry-run"])
    assert result.exit_code == 1
    assert "status=fixable" in result.stdout and "[OK: " not in result.stdout
    assert source.read_text(encoding="utf-8") == original


def _write_config(root: Path, body: str) -> None:
    path = root / ".devkit" / "config.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def _broken_link_workspace(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "a.md").write_text("[broken](missing.md)\n", encoding="utf-8")


def test_cli_phase_override_parks_rule_in_hygiene(tmp_path: Path) -> None:
    _broken_link_workspace(tmp_path)
    _write_config(tmp_path, '[rules.phase_overrides]\nRULE-markdown-link = "hygiene"\n')
    runner = CliRunner()

    linter = runner.invoke(cli, ["check", "-w", str(tmp_path)])
    assert linter.exit_code == 0, linter.output
    assert "RULE-markdown-link" not in linter.output and "[OK: " in linter.output
    assert "PHASE_OVERRIDE" not in linter.output

    hygiene = runner.invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene"])
    assert hygiene.exit_code == 1
    assert "[PHASE_OVERRIDE: RULE-markdown-link=hygiene default=linter source=.devkit/config.toml remaining=1]" in (
        hygiene.output
    )


def test_cli_phase_override_reports_remaining_zero(tmp_path: Path) -> None:
    _write_config(tmp_path, '[rules.phase_overrides]\nRULE-markdown-link = "hygiene"\n')
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene"])
    assert result.exit_code == 0, result.output
    assert "remaining=0]" in result.stdout
    assert "NOTICE" not in result.stdout  # a notice is an advisory on stderr, never a stdout kind
    assert "[NOTICE] (RULES_PROMOTION_READY) phase transitions are ready (remaining=0): RULE-markdown-link" in (
        result.stderr
    )
    assert "[TARGET] .devkit/config.toml\n" in result.stderr
    assert "[FIX]    drop RULE-markdown-link from [rules.phase_overrides] in .devkit/config.toml" in result.stderr
    as_json = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene", "--format", "json"])
    assert [n["code"] for n in json.loads(as_json.stdout)["notices"]] == ["RULES_PROMOTION_READY"]
    quiet = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene", "-q"])
    assert quiet.exit_code == 0 and quiet.stderr == ""


def test_cli_targeted_hygiene_run_reports_no_transition(tmp_path: Path) -> None:
    _broken_link_workspace(tmp_path)
    (tmp_path / "b.md").write_text("# fine\n", encoding="utf-8")
    _write_config(tmp_path, '[rules.phase_overrides]\nRULE-markdown-link = "hygiene"\n')
    targeted = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene", "b.md"])
    assert targeted.exit_code == 0, targeted.output
    assert "PHASE_OVERRIDE" not in targeted.stdout and "RULES_PROMOTION_READY" not in targeted.stderr
    as_json = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene", "b.md", "--format", "json"])
    assert json.loads(as_json.stdout)["notices"] == []


def test_cli_json_output_stays_a_violation_list_with_effective_phase(tmp_path: Path) -> None:
    _broken_link_workspace(tmp_path)
    _write_config(tmp_path, '[rules.phase_overrides]\nRULE-markdown-link = "hygiene"\n')
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene", "--format", "json"])
    data = json.loads(result.stdout)["violations"]
    links = [v for v in data if v["rule_id"] == "RULE-markdown-link"]
    assert links and all(v["phase"] == "hygiene" for v in links)


def test_cli_invalid_rules_config_fails(tmp_path: Path) -> None:
    _write_config(tmp_path, '[rules.phase_overrides]\nRULE-markdown-link = "linter"\n')
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path)])
    assert result.exit_code == 2
    assert "is not 'hygiene'" in result.output


def test_cli_override_for_unknown_rule_fails(tmp_path: Path) -> None:
    _write_config(tmp_path, '[rules.phase_overrides]\nRULE-nope = "hygiene"\n')
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--format", "json"])
    assert result.exit_code == 2
    data = json.loads(result.stdout)
    assert data["violations"] == [] and [e["code"] for e in data["errors"]] == ["RULES_POLICY_INVALID"]
    assert data["errors"][0]["exit_code"] == 2 and data["errors"][0]["rule_id"] == "RULE-nope"
    assert "unknown rule: RULE-nope" in data["errors"][0]["message"] and result.stderr == ""


def test_cli_promotion_reported_for_custom_hygiene_rule(tmp_path: Path) -> None:
    rules = tmp_path / "rules"
    (rules / "todo").mkdir(parents=True)
    (rules / "todo/todo.py").write_text("""from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation
from devkit_agt.features.rules.services.builtins import BaseRule


class NoTodoRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id="RULE-no-todo",
            name="no-todo",
            description="TODO markers are debt",
            phase=Phase.HYGIENE,
            severity=Severity.WARNING,
            promote_to=Phase.LINTER,
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        out = []
        for p in ctx.cache.find_files(ctx.workspace_root, extensions=(".md",)):
            if "TODO" in ctx.cache.read_text(p):
                rel = p.relative_to(ctx.workspace_root).as_posix()
                out.append(Violation(self.id, rel, 1, "TODO found", severity=self.severity, phase=self.phase))
        return out
""")
    (tmp_path / "notes.md").write_text("TODO later\n")
    runner = CliRunner()

    linter = runner.invoke(cli, ["check", "-w", str(tmp_path), "--rules-dir", str(rules)])
    assert linter.exit_code == 0
    assert "PROMOTION" not in linter.output

    hygiene = runner.invoke(cli, ["check", "-w", str(tmp_path), "--rules-dir", str(rules), "--phase", "hygiene"])
    assert hygiene.exit_code == 0  # warnings do not fail
    assert "[PROMOTION: RULE-no-todo=hygiene promote_to=linter remaining=1]" in hygiene.output
    assert "RULES_PROMOTION_READY" not in hygiene.stderr

    (tmp_path / "notes.md").write_text("done\n")
    ready = runner.invoke(cli, ["check", "-w", str(tmp_path), "--rules-dir", str(rules), "--phase", "hygiene"])
    assert "[NOTICE] (RULES_PROMOTION_READY) phase transitions are ready (remaining=0): RULE-no-todo" in ready.stderr
    assert "[TARGET] rules/todo/todo.py\n" in ready.stderr  # the file that declares the rule, not its ID


def test_cli_phases_command_text_and_json(tmp_path: Path) -> None:
    _write_config(tmp_path, '[rules.phase_overrides]\nRULE-markdown-link = "hygiene"\n')
    runner = CliRunner()

    text = runner.invoke(cli, ["phases", "-w", str(tmp_path)])
    assert text.exit_code == 0, text.output
    assert "[PHASE: RULE-markdown-link default=linter effective=hygiene overridden=yes promote_to=-]" in text.output

    as_json = runner.invoke(cli, ["phases", "-w", str(tmp_path), "--format", "json"])
    data = {e["rule_id"]: e for e in json.loads(as_json.stdout)["rules"]}
    assert data["RULE-markdown-link"] == {
        "rule_id": "RULE-markdown-link",
        "default_phase": "linter",
        "effective_phase": "hygiene",
        "overridden": True,
        "promote_to": None,
    }
    assert data["RULE-file-length"]["effective_phase"] == "hygiene"
    assert data["RULE-file-length"]["overridden"] is False


def test_cli_phases_command_flags_unknown_override(tmp_path: Path) -> None:
    _write_config(tmp_path, '[rules.phase_overrides]\nRULE-nope = "hygiene"\n')
    result = CliRunner().invoke(cli, ["phases", "-w", str(tmp_path)])
    assert result.exit_code == 2
    assert "unknown rule: RULE-nope" in result.stderr


# --- settings, severity overrides, guides, explain --------------------------


def _sized_doc(root: Path, rel: str, size: int) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x" * size)


def test_cli_settings_override_by_path_and_guide_line(tmp_path: Path) -> None:
    _sized_doc(tmp_path, "docs/a.md", 50)
    _sized_doc(tmp_path, "docs/research/b.md", 50)
    _write_config(
        tmp_path,
        "[rules.settings.RULE-file-length]\nmax_bytes = 30\n"
        "[[rules.settings.RULE-file-length.overrides]]\npath = 'docs/research/**'\nmax_bytes = 100\n",
    )
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene"])
    assert result.exit_code == 0, result.output
    assert "docs/research/b.md" not in result.output
    assert "[VIOLATION: RULE-file-length severity=warning file=docs/a.md line=1 status=open" in result.output
    assert " guide=" in result.output and "file_length/guide.md]" in result.output

    as_json = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene", "--format", "json"])
    assert as_json.exit_code == 0
    violation = json.loads(as_json.stdout)["violations"][0]
    assert (violation["rule_id"], violation["file"], violation["line"]) == ("RULE-file-length", "docs/a.md", 1)
    assert violation["message"] == "File exceeds byte budget (50 > 30 bytes)"
    assert (violation["phase"], violation["severity"]) == ("hygiene", "warning")


def test_cli_invalid_settings_fail_before_checks(tmp_path: Path) -> None:
    _write_config(tmp_path, "[rules.settings.RULE-file-length]\nmax_bytes = 'many'\n")
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--format", "json"])
    assert result.exit_code == 2
    data = json.loads(result.stdout)
    assert data["violations"] == [] and [e["code"] for e in data["errors"]] == ["RULES_SETTINGS_INVALID"]
    assert "RULE-file-length: settings.max_bytes: expected integer" in data["errors"][0]["message"]


def test_cli_severity_override_turns_warning_into_error(tmp_path: Path) -> None:
    _sized_doc(tmp_path, "docs/a.md", 50000)
    _write_config(tmp_path, '[rules.severity_overrides]\nRULE-file-length = "error"\n')
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene"])
    assert result.exit_code == 1
    assert "[VIOLATION: RULE-file-length severity=error" in result.output


def test_cli_explain_text_and_json(tmp_path: Path) -> None:
    _write_config(
        tmp_path,
        '[rules.severity_overrides]\nRULE-file-length = "error"\n'
        "[rules.settings.RULE-file-length]\nmax_bytes = 300\n"
        "[[rules.settings.RULE-file-length.overrides]]\npath = 'docs/**'\nmax_bytes = 800\n",
    )
    runner = CliRunner()
    text = runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-file-length"])
    assert text.exit_code == 0, text.output
    assert "severity=warning effective_severity=error" in text.output
    assert "[SETTING: max_bytes=300 default=49152]" in text.output
    assert "[SETTING_OVERRIDE: path=docs/** max_bytes=800]" in text.output
    assert "# [RULE-file-length]" in text.output

    as_json = runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-file-length", "--format", "json"])
    payload = json.loads(as_json.stdout)
    assert payload["errors"] == [] and payload["notices"] == []
    data = payload["rule"]
    assert data["effective_severity"] == "error" and data["settings"]["settings"]["max_bytes"] == 300
    assert data["settings"]["overrides"] == [{"path": "docs/**", "max_bytes": 800}]

    unknown = runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-nope"])
    assert unknown.exit_code == 2 and "unknown rule: RULE-nope" in unknown.stderr

    plain = runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-markdown-link"])
    assert plain.exit_code == 0 and "[SETTINGS: none]" in plain.output
    assert plain.output.splitlines()[0].endswith(" inputs=-]")
    undeclared = runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-markdown-link", "--format", "json"])
    assert json.loads(undeclared.stdout)["rule"]["inputs"] is None


DECLARED_RULE = """from devkit_agt.features.rules import RuleContext, Violation
from devkit_agt.features.rules.services.builtins import BaseRule


class DeclaredRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id="RULE-declared", name="declared", description="d", inputs=("**/*.py", ".devkit/architecture.toml")
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        return [Violation(self.id, "src/a.py", 1, "seeded")]
"""


def test_cli_explain_shows_declared_inputs(tmp_path: Path) -> None:
    rules = tmp_path / "rules"
    (rules / "declared").mkdir(parents=True)
    (rules / "declared" / "__init__.py").write_text(DECLARED_RULE)
    runner = CliRunner()
    text = runner.invoke(cli, ["explain", "-w", str(tmp_path), "--rules-dir", str(rules), "RULE-declared"])
    assert text.exit_code == 0, text.output
    assert text.output.splitlines()[0].endswith(" guide=- inputs=**/*.py,.devkit/architecture.toml]")
    as_json = runner.invoke(
        cli, ["explain", "-w", str(tmp_path), "--rules-dir", str(rules), "RULE-declared", "--format", "json"]
    )
    assert as_json.exit_code == 0 and json.loads(as_json.stdout)["rule"]["inputs"] == [
        "**/*.py",
        ".devkit/architecture.toml",
    ]


def test_cli_check_output_is_unchanged_when_a_rule_is_skipped(tmp_path: Path) -> None:
    rules = tmp_path / "rules"
    (rules / "declared").mkdir(parents=True)
    (rules / "declared" / "__init__.py").write_text(DECLARED_RULE)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "a.md").write_text("# A\n")
    runner = CliRunner()
    args = ["check", "-w", str(tmp_path), "--rules-dir", str(rules), "docs/a.md"]
    text = runner.invoke(cli, args)
    assert text.exit_code == 0 and text.output == (
        f"[SUMMARY: errors=0 warnings=0 infos=0 notices=0 fixed=0 rules={len(BUILTIN_LINTER_RULES) + 1}]\n"
        "[OK: no error-severity violation remains]\n"
    )
    as_json = runner.invoke(cli, [*args, "--format", "json"])
    assert as_json.exit_code == 0 and set(json.loads(as_json.stdout)) == {"violations", "errors", "notices", "summary"}
    python = runner.invoke(cli, ["check", "-w", str(tmp_path), "--rules-dir", str(rules), "rules"])
    assert python.exit_code == 1 and "[VIOLATION: RULE-declared" in python.output


# --- synchronized rule assets -----------------------------------------------


def test_cli_loads_rules_recorded_in_installation_receipt(tmp_path: Path) -> None:
    rules_dir = tmp_path / ".devkit/managed/team/rules"
    rules_dir.mkdir(parents=True)
    (rules_dir / "no_todo.py").write_text("""from devkit_agt.features.rules import RuleContext, Violation
from devkit_agt.features.rules.services.builtins import BaseRule


class NoTodoRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(id="RULE-no-todo", name="no-todo", description="no TODO")

    def check(self, ctx: RuleContext) -> list[Violation]:
        out = []
        for p in ctx.cache.find_files(ctx.workspace_root, extensions=(".md",)):
            if "TODO" in ctx.cache.read_text(p):
                out.append(Violation(self.id, p.relative_to(ctx.workspace_root).as_posix(), 1, "TODO found"))
        return out
""")
    write_receipt(
        tmp_path,
        [{"bundle": "team", "id": "rules", "kind": "rule", "paths": [".devkit/managed/team/rules/no_todo.py"]}],
        digests(tmp_path, ".devkit/managed/team/rules/no_todo.py"),
    )
    (tmp_path / "notes.md").write_text("TODO\n")
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--format", "json"])
    assert result.exit_code == 1
    assert [v["rule_id"] for v in json.loads(result.stdout)["violations"]] == ["RULE-no-todo"]
    phases = CliRunner().invoke(cli, ["phases", "-w", str(tmp_path)])
    assert "RULE-no-todo" in phases.output


# --- git snapshot gates -----------------------------------------------------


def _git(root: Path, *args: str) -> str:
    import subprocess

    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout.strip()


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "t@example.com")
    _git(root, "config", "user.name", "t")
    (root / "README.md").write_text("# Repo\n")
    _git(root, "add", ".")
    _git(root, "commit", "-q", "-m", "init")
    return root


def test_cli_staged_gate_sees_only_the_index(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "docs").mkdir()
    (root / "docs/a.md").write_text("[ok](../README.md)\n")
    _git(root, "add", "docs")
    (root / "docs/a.md").write_text("[broken](missing.md)\n")  # unstaged breakage is invisible
    (root / ".env").write_text("SECRET=1\n")  # untracked, never in the snapshot

    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged"])
    assert result.exit_code == 0, result.output
    assert "[SNAPSHOT: mode=staged" in result.output and "changed=1" in result.output
    assert "[OK: " in result.output

    _git(root, "add", "docs")
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged", "--format", "json"])
    assert result.exit_code == 1
    assert [v["rule_id"] for v in json.loads(result.stdout)["violations"]] == ["RULE-markdown-link"]


def test_cli_staged_gate_runs_safety_rules_and_reads_snapshot_config(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "secrets.txt").write_text("-----BEGIN " + "RSA PRIVATE KEY-----\n")
    (root / "app.db").write_bytes(b"x")
    _git(root, "add", "-f", "secrets.txt", "app.db")
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged", "--format", "json"])
    assert result.exit_code == 1
    assert sorted(v["rule_id"] for v in json.loads(result.stdout)["violations"]) == [
        "RULE-clean-artifacts",
        "RULE-secret-leak",
    ]

    # Policy comes from the snapshot: an unstaged config edit does not apply.
    _write_config(root, '[rules.severity_overrides]\nRULE-secret-leak = "warning"\n')
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged", "--format", "json"])
    assert all(v["severity"] == "error" for v in json.loads(result.stdout)["violations"])
    _git(root, "add", ".devkit")
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged", "--format", "json"])
    secret = [v for v in json.loads(result.stdout)["violations"] if v["rule_id"] == "RULE-secret-leak"]
    assert secret and secret[0]["severity"] == "warning"


def test_cli_staged_gate_with_nothing_staged(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged"])
    assert result.exit_code == 0 and "[OK: no changed files in the snapshot; nothing to check]" in result.output
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged", "--format", "json"])
    assert result.exit_code == 0 and json.loads(result.stdout) == {
        "violations": [],
        "errors": [],
        "notices": [],
        "summary": {
            "errors": 0,
            "warnings": 0,
            "infos": 0,
            "notices": 0,
            "fixed": 0,
            "rules": 0,
        },
    }


def test_cli_ci_gate_uses_base_ref(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    _git(root, "checkout", "-q", "-b", "feature")
    (root / "docs").mkdir()
    (root / "docs/a.md").write_text("[broken](missing.md)\n")
    _git(root, "add", ".")
    _git(root, "commit", "-q", "-m", "feature")
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--ci", "--base", "main", "--format", "json"])
    assert result.exit_code == 1
    assert [v["file"] for v in json.loads(result.stdout)["violations"]] == ["docs/a.md"]


def test_cli_snapshot_flag_validation(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    runner = CliRunner()
    both = runner.invoke(cli, ["check", "-w", str(root), "--staged", "--ci"])
    assert both.exit_code == 2 and "mutually exclusive" in both.stderr
    with_file = runner.invoke(cli, ["check", "-w", str(root), "--staged", "README.md"])
    assert with_file.exit_code == 2 and "takes no file arguments" in with_file.stderr
    hygiene = runner.invoke(cli, ["check", "-w", str(root), "--staged", "--phase", "hygiene"])
    assert hygiene.exit_code == 2 and "runs the linter phase only" in hygiene.stderr
    outside = runner.invoke(cli, ["check", "-w", str(tmp_path), "--staged"])
    assert outside.exit_code == 2 and "not inside a Git work tree" in outside.output
    assert "Usage:" not in outside.output  # an evaluation failure, not a usage error


NO_TODO_RULE = """from devkit_agt.features.rules import RuleContext, Violation
from devkit_agt.features.rules.services.builtins import BaseRule


class NoTodoRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(id="RULE-no-todo", name="no-todo", description="no TODO")

    def check(self, ctx: RuleContext) -> list[Violation]:
        out = []
        for p in ctx.cache.find_files(ctx.workspace_root, extensions=(".md",)):
            if "TODO" in ctx.cache.read_text(p):
                out.append(Violation(self.id, p.relative_to(ctx.workspace_root).as_posix(), 1, "TODO found"))
        return out
"""


def _managed_rule_repo(tmp_path: Path) -> Path:
    """A repo whose committed receipt lists a managed rule while ``.devkit/managed/`` is Git-ignored."""
    import hashlib

    root = _repo(tmp_path)
    (root / ".gitignore").write_text(".devkit/managed/\n")
    rule_path = ".devkit/managed/team/rules/no_todo.py"
    (root / rule_path).parent.mkdir(parents=True)
    (root / rule_path).write_text(NO_TODO_RULE)
    write_receipt(
        root,
        [{"bundle": "team", "id": "rules", "kind": "rule", "paths": [rule_path]}],
        {rule_path: hashlib.sha256(NO_TODO_RULE.encode()).hexdigest()},
    )
    _git(root, "add", ".")
    _git(root, "commit", "-q", "-m", "devkit sync")
    assert ".devkit/managed" not in _git(root, "ls-files")
    return root


def test_cli_staged_gate_loads_ignored_managed_rules_pinned_by_the_receipt(tmp_path: Path) -> None:
    root = _managed_rule_repo(tmp_path)
    (root / "notes.md").write_text("TODO\n")
    _git(root, "add", "notes.md")
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged", "--format", "json"])
    assert result.exit_code == 1, result.output
    assert [v["rule_id"] for v in json.loads(result.stdout)["violations"]] == ["RULE-no-todo"]


def test_cli_staged_gate_keeps_guides_of_snapshot_rules(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "rules/todo").mkdir(parents=True)
    (root / "rules/todo/todo.py").write_text(
        NO_TODO_RULE.replace('description="no TODO")', 'description="no TODO", guide="todo_guide.md")')
    )
    (root / "rules/todo/todo_guide.md").write_text("# Guide\n")
    (root / "notes.md").write_text("TODO\n")
    _git(root, "add", ".")
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged", "--rules-dir", str(root / "rules")])
    assert result.exit_code == 1, result.output
    assert "[VIOLATION: RULE-no-todo " in result.output and " guide=rules/todo/todo_guide.md]" in result.output


def test_cli_staged_gate_rejects_managed_rule_that_drifted_from_the_receipt(tmp_path: Path) -> None:
    root = _managed_rule_repo(tmp_path)
    (root / "notes.md").write_text("fine\n")
    _git(root, "add", "notes.md")
    (root / ".devkit/managed/team/rules/no_todo.py").write_text(NO_TODO_RULE + "\n# edited\n")
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged"])
    assert result.exit_code == 2
    assert "differs from the hash in the receipt" in result.stderr
    (root / ".devkit/managed/team/rules/no_todo.py").unlink()
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged"])
    assert result.exit_code == 2
    assert "(RULES_LOAD_FAILED)" in result.stderr and "[FIX]    uv run devkit sync" in result.stderr


def test_cli_missing_managed_rule_fails_in_working_tree_check(tmp_path: Path) -> None:
    write_receipt(tmp_path, [{"bundle": "team", "id": "rules", "kind": "rule", "paths": [".devkit/managed/team/r.py"]}])
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path)])
    assert result.exit_code == 2
    assert "synchronized rule .devkit/managed/team/r.py is missing" in result.stderr


# --- directory targets, exclusions, removed options, exit codes ---------------


def _two_broken_docs(root: Path) -> None:
    (root / "docs/research").mkdir(parents=True)
    (root / "docs/a.md").write_text("[broken](missing.md)\n", encoding="utf-8")
    (root / "docs/research/b.md").write_text("[broken](missing.md)\n", encoding="utf-8")
    (root / "README.md").write_text("[broken](missing.md)\n", encoding="utf-8")


def test_cli_directory_target_expands_recursively(tmp_path: Path) -> None:
    _two_broken_docs(tmp_path)
    (tmp_path / "docs/node_modules").mkdir()
    (tmp_path / "docs/node_modules/ignored.md").write_text("[broken](missing.md)\n", encoding="utf-8")
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--format", "json", "docs"])
    assert result.exit_code == 1
    assert sorted(v["file"] for v in json.loads(result.stdout)["violations"]) == ["docs/a.md", "docs/research/b.md"]

    mixed = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--format", "json", "docs/research", "README.md"])
    assert sorted(v["file"] for v in json.loads(mixed.stdout)["violations"]) == ["README.md", "docs/research/b.md"]


def test_cli_invalid_target_fails_before_evaluation(tmp_path: Path) -> None:
    _two_broken_docs(tmp_path)
    runner = CliRunner()
    missing = runner.invoke(cli, ["check", "-w", str(tmp_path), "docs/nope.md"])
    assert missing.exit_code == 2
    assert "(RULES_TARGET_INVALID)" in missing.stderr and "docs/nope.md" in missing.stderr
    assert "broken" not in missing.stdout

    outside = runner.invoke(cli, ["check", "-w", str(tmp_path), "../elsewhere"])
    assert outside.exit_code == 2 and "(RULES_TARGET_INVALID)" in outside.stderr

    fixed = runner.invoke(cli, ["fix", "-w", str(tmp_path), "--dry-run", "docs/nope"])
    assert fixed.exit_code == 2 and "(RULES_TARGET_INVALID)" in fixed.stderr


def test_cli_target_directory_without_files_checks_nothing(tmp_path: Path) -> None:
    _two_broken_docs(tmp_path)
    (tmp_path / "empty").mkdir()
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--format", "json", "empty"])
    assert result.exit_code == 0 and json.loads(result.stdout) == {
        "violations": [],
        "errors": [],
        "notices": [],
        "summary": {
            "errors": 0,
            "warnings": 0,
            "infos": 0,
            "notices": 0,
            "fixed": 0,
            "rules": len(BUILTIN_LINTER_RULES),
        },
    }


def test_cli_exclude_patterns_drop_files_from_targets_and_scans(tmp_path: Path) -> None:
    _two_broken_docs(tmp_path)
    _write_config(tmp_path, '[rules]\nexclude = ["docs/research/**"]\n')
    runner = CliRunner()

    whole = runner.invoke(cli, ["check", "-w", str(tmp_path), "--format", "json"])
    assert sorted(v["file"] for v in json.loads(whole.stdout)["violations"]) == ["README.md", "docs/a.md"]

    directory = runner.invoke(cli, ["check", "-w", str(tmp_path), "--format", "json", "docs"])
    assert [v["file"] for v in json.loads(directory.stdout)["violations"]] == ["docs/a.md"]

    explicit = runner.invoke(cli, ["check", "-w", str(tmp_path), "--format", "json", "docs/research/b.md"])
    assert explicit.exit_code == 0 and json.loads(explicit.stdout) == {
        "violations": [],
        "errors": [],
        "notices": [],
        "summary": {
            "errors": 0,
            "warnings": 0,
            "infos": 0,
            "notices": 0,
            "fixed": 0,
            "rules": len(BUILTIN_LINTER_RULES),
        },
    }


def test_cli_excluded_files_remain_link_repair_candidates(tmp_path: Path) -> None:
    (tmp_path / "docs/research").mkdir(parents=True)
    (tmp_path / "docs/research/target.md").write_text("# Target\n", encoding="utf-8")
    (tmp_path / "docs/a.md").write_text("[t](wrong/target.md)\n", encoding="utf-8")
    _write_config(tmp_path, '[rules]\nexclude = ["docs/research/**"]\n')
    result = CliRunner().invoke(cli, ["fix", "-w", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert (tmp_path / "docs/a.md").read_text(encoding="utf-8") == "[t](research/target.md)\n"


def test_cli_invalid_exclude_pattern_fails_before_rules(tmp_path: Path) -> None:
    _two_broken_docs(tmp_path)
    _write_config(tmp_path, '[rules]\nexclude = ["/docs/**"]\n')
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--format", "json"])
    assert result.exit_code == 2
    assert "exclude[0]" in json.loads(result.stdout)["error"]["message"]
    assert "broken" not in result.stdout


def test_cli_summary_only_is_an_unknown_option(tmp_path: Path) -> None:
    """SPEC-remove-unused-cli-options AC-05: ``check`` and ``fix`` refuse ``--summary-only``; findings stay listed."""
    _two_broken_docs(tmp_path)
    runner = CliRunner()
    for command in ("check", "fix"):
        refused = runner.invoke(cli, [command, "-w", str(tmp_path), "--summary-only"])
        assert refused.exit_code == 2 and "No such option '--summary-only'" in refused.stderr
    assert (tmp_path / "docs/a.md").read_text(encoding="utf-8") == "[broken](missing.md)\n"
    result = runner.invoke(cli, ["check", "-w", str(tmp_path)])
    assert result.exit_code == 1 and result.output.count("[VIOLATION: RULE-markdown-link") == 3
    assert "[SUMMARY: errors=3 warnings=0 infos=0 notices=0 fixed=0 rules=" in result.output
    assert "[RULE_COUNTS:" not in result.output


def test_cli_exit_codes_distinguish_violations_from_failures(tmp_path: Path) -> None:
    _broken_link_workspace(tmp_path)
    runner = CliRunner()
    assert runner.invoke(cli, ["check", "-w", str(tmp_path)]).exit_code == 1  # unresolved violations
    rules = tmp_path / "rules"
    (rules / "boom").mkdir(parents=True)
    (rules / "boom/boom.py").write_text("""from devkit_agt.features.rules.services.builtins import BaseRule


class Boom(BaseRule):
    def __init__(self) -> None:
        super().__init__(id="RULE-boom", name="boom", description="raises")

    def check(self, ctx):
        raise RuntimeError("boom")
""")
    failed = runner.invoke(cli, ["check", "-w", str(tmp_path), "--rules-dir", str(rules)])
    assert failed.exit_code == 2  # execution error, even though violations also exist
    assert "Rule execution error (RULE-boom)" in failed.stderr


# --- project root, snapshot root and rules directories -----------------------


def test_cli_defaults_to_the_project_root_of_the_current_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / ".devkit").mkdir()
    (tmp_path / "README.md").write_text("[broken](missing.md)\n")
    (tmp_path / "docs/deep").mkdir(parents=True)
    monkeypatch.chdir(tmp_path / "docs/deep")
    result = CliRunner().invoke(cli, ["check", "--format", "json"])
    assert result.exit_code == 1
    assert [v["file"] for v in json.loads(result.stdout)["violations"]] == ["README.md"]


def test_cli_snapshot_requires_the_repository_top_level(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = _repo(tmp_path)
    (root / "pkg").mkdir()
    (root / "pkg/a.md").write_text("[broken](missing.md)\n")
    _git(root, "add", "pkg")
    explicit = CliRunner().invoke(cli, ["check", "-w", str(root / "pkg"), "--staged"])
    assert explicit.exit_code == 2 and "top level" in explicit.output
    # Without -w the project root (here the repository top level) is used, from any subdirectory.
    monkeypatch.chdir(root / "pkg")
    implicit = CliRunner().invoke(cli, ["check", "--staged", "--format", "json"])
    assert implicit.exit_code == 1
    assert [v["file"] for v in json.loads(implicit.stdout)["violations"]] == ["pkg/a.md"]


@pytest.mark.parametrize("mode", [["--staged"], []])
def test_cli_base_requires_ci(tmp_path: Path, mode: list[str]) -> None:
    root = _repo(tmp_path)
    (root / "a.md").write_text("[broken](missing.md)\n")
    result = CliRunner().invoke(cli, ["check", "-w", str(root), *mode, "--base", "main", "--format", "json"])
    assert result.exit_code == 2
    error = json.loads(result.stdout)["error"]
    assert error["code"] == "ARGUMENT_INVALID" and "--base applies to --ci only" in error["message"]


def test_cli_staged_gate_resolves_links_to_tracked_symlinks(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "docs").mkdir()
    (root / "docs/v2.md").write_text("# v2\n")
    (root / "docs/latest.md").symlink_to("v2.md")
    (root / "a.md").write_text("[latest](docs/latest.md)\n")
    _git(root, "add", ".")
    assert CliRunner().invoke(cli, ["check", "-w", str(root), "a.md"]).exit_code == 0
    staged = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged"])
    assert staged.exit_code == 0, staged.output


def test_cli_snapshot_rules_dir_must_be_in_the_repository(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    outside = tmp_path / "outside-rules"
    outside.mkdir()
    (root / "a.md").write_text("x\n")
    _git(root, "add", "a.md")
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged", "--rules-dir", str(outside)])
    assert result.exit_code == 2 and "outside the repository" in result.output


# --- output -------------------------------------------------------------------


def test_cli_info_findings_are_counted(tmp_path: Path) -> None:
    _broken_link_workspace(tmp_path)
    _write_config(tmp_path, '[rules.severity_overrides]\nRULE-markdown-link = "info"\n')
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path)])
    assert result.exit_code == 0
    assert "[VIOLATION: RULE-markdown-link severity=info" in result.output
    assert "[SUMMARY: errors=0 warnings=0 infos=1 notices=0 fixed=0 rules=" in result.output


def test_cli_errors_without_findings_print_no_empty_summary(tmp_path: Path) -> None:
    _write_config(tmp_path, '[rules.severity_overrides]\nRULE-nope = "warning"\n')
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path)])
    assert result.exit_code == 2
    assert result.stdout == ""
    assert "severity override for unknown rule: RULE-nope" in result.stderr


# --- phases and explain ---------------------------------------------------------


def test_cli_phases_validates_the_whole_policy(tmp_path: Path) -> None:
    _write_config(tmp_path, '[rules.severity_overrides]\nRULE-file-length = "warning"\n')
    result = CliRunner().invoke(cli, ["phases", "-w", str(tmp_path)])
    assert result.exit_code == 2 and "redundant" in result.stderr
    _write_config(tmp_path, "[rules.settings.RULE-file-length]\nmax_bytes = 'x'\n")
    assert CliRunner().invoke(cli, ["phases", "-w", str(tmp_path)]).exit_code == 2


def test_cli_explain_reports_only_its_rules_problems_as_errors(tmp_path: Path) -> None:
    _write_config(
        tmp_path,
        '[rules.severity_overrides]\nRULE-file-length = "warning"\n[rules.settings.RULE-markdown-link]\nx = 1\n',
    )
    runner = CliRunner()
    other = runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-secret-leak"])
    assert other.exit_code == 0, other.output
    assert "[WARN]   (RULES_POLICY_INVALID) severity override for RULE-file-length is redundant" in other.stderr
    assert "[ACTION] CONTINUE — " in other.stderr
    assert runner.invoke(cli, ["explain", "-w", str(tmp_path), "--strict", "RULE-secret-leak"]).exit_code == 1
    own = runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-file-length"])
    assert own.exit_code == 2 and "[ERROR]  (RULES_POLICY_INVALID) severity override for RULE-file-length" in own.stderr
    assert own.stderr.index("[WARN]   (RULES_POLICY_INVALID) settings for RULE-markdown-link") < own.stderr.index(
        "[ERROR]  (RULES_POLICY_INVALID) severity override for RULE-file-length"
    )  # warnings first, the decisive error last
    as_json = runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-file-length", "--format", "json"])
    assert as_json.exit_code == 2
    data = json.loads(as_json.stdout)
    assert data["rule"]["rule_id"] == "RULE-file-length"
    assert [e["code"] for e in data["errors"]] == ["RULES_POLICY_INVALID"]
    assert [(w["rule_id"], w["level"]) for w in data["notices"]] == [("RULE-markdown-link", "WARNING")]


def test_cli_deletion_only_commit_rechecks_linking_files(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    (root / "docs").mkdir()
    (root / "docs/target.md").write_text("# T\n")
    (root / "docs/index.md").write_text("[t](target.md)\n")
    _git(root, "add", ".")
    _git(root, "commit", "-q", "-m", "docs")
    _git(root, "rm", "-q", "docs/target.md")
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged", "--format", "json"])
    assert result.exit_code == 1, result.output
    assert [v["file"] for v in json.loads(result.stdout)["violations"]] == ["docs/index.md"]


# --- exit-code convention: 0 nothing found, 1 findings, 2 could not run -------


def test_exit_codes_of_check_and_fix(tmp_path: Path) -> None:
    runner = CliRunner()
    assert runner.invoke(cli, ["check", "-w", str(tmp_path)]).exit_code == 0
    _broken_link_workspace(tmp_path)
    assert runner.invoke(cli, ["check", "-w", str(tmp_path)]).exit_code == 1
    assert runner.invoke(cli, ["fix", "-w", str(tmp_path)]).exit_code == 1  # nothing to repair it with
    assert runner.invoke(cli, ["check", "-w", str(tmp_path), "--staged", "--ci"]).exit_code == 2  # usage
    _write_config(tmp_path, "[rules]\nunknown = 1\n")
    for command in ("check", "fix"):
        result = runner.invoke(cli, [command, "-w", str(tmp_path)])
        assert result.exit_code == 2 and "[ERROR]  (RULES_CONFIG_INVALID)" in result.stderr
        assert "[TARGET] .devkit/config.toml" in result.stderr


def test_exit_code_of_fix_that_repairs_everything(tmp_path: Path) -> None:
    _fixable_link_workspace(tmp_path)
    assert CliRunner().invoke(cli, ["fix", "-w", str(tmp_path)]).exit_code == 0


def test_json_check_that_cannot_run_prints_the_error_envelope(tmp_path: Path) -> None:
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--format", "json", "nope.md"])
    assert result.exit_code == 2
    error = json.loads(result.stdout)["error"]
    assert (error["code"], error["advisory"]["mode"]) == ("RULES_TARGET_INVALID", "INPUT_ERROR")


@pytest.mark.parametrize(
    "args",
    [
        ("check", "--staged", "--ci"),
        ("check", "--staged", "README.md"),
        ("check", "--base", "x", "--staged"),
        ("check", "--rules-dir", "missing"),
        ("phases", "--rules-dir", "missing"),
        ("explain", "RULE-nope"),
    ],
)
@pytest.mark.contract("CAP-CLI-agent-cli-toolkit#argument-errors")
def test_argument_errors_in_json_mode_print_one_document(tmp_path: Path, args: tuple[str, ...]) -> None:
    result = CliRunner().invoke(cli, [*args, "-w", str(tmp_path), "--format", "json"])
    assert result.exit_code == 2, result.output
    error = json.loads(result.stdout)["error"]
    assert (error["code"], error["advisory"]["mode"]) == ("ARGUMENT_INVALID", "INPUT_ERROR")


def test_missing_workspace_root_is_an_argument_error(tmp_path: Path) -> None:
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path / "nope"), "--format", "JSON"])
    assert result.exit_code == 2
    assert json.loads(result.stdout)["error"]["code"] == "ARGUMENT_INVALID"


def test_unreadable_config_is_the_core_config_error(tmp_path: Path) -> None:
    _write_config(tmp_path, "[rules\n")
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--format", "json"])
    assert result.exit_code == 2
    assert json.loads(result.stdout)["error"]["code"] == "CONFIG_INVALID"


def test_exit_codes_of_phases(tmp_path: Path) -> None:
    runner = CliRunner()
    assert runner.invoke(cli, ["phases", "-w", str(tmp_path)]).exit_code == 0
    as_json = runner.invoke(cli, ["phases", "-w", str(tmp_path), "--format", "json"])
    assert set(json.loads(as_json.stdout)) == {"rules", "errors"}
    _write_config(tmp_path, '[rules.phase_overrides]\nRULE-nope = "hygiene"\n')
    result = runner.invoke(cli, ["phases", "-w", str(tmp_path)])
    assert (
        result.exit_code == 2 and "(RULES_POLICY_INVALID) phase override for unknown rule: RULE-nope" in result.stderr
    )


@pytest.mark.contract("CAP-CLI-agent-cli-toolkit#errors")
def test_exit_codes_of_explain(tmp_path: Path) -> None:
    runner = CliRunner()
    assert runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-file-length"]).exit_code == 0
    unknown = runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-nope", "--format", "json"])
    assert unknown.exit_code == 2 and unknown.stderr == ""
    assert json.loads(unknown.stdout)["error"]["code"] == "ARGUMENT_INVALID"
    as_text = runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-nope"])
    assert as_text.exit_code == 2 and "[ACTION] INPUT_ERROR" in as_text.stderr


@pytest.mark.contract("CAP-CLI-agent-cli-toolkit#unexpected-exceptions")
def test_unexpected_errors_exit_2_as_advisories(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def explode(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("disk on fire")

    monkeypatch.setattr("devkit_agt.features.rules.cli.commands.RunProjectRulesUseCase.execute", explode)
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path)])
    assert result.exit_code == 2
    assert (
        "[ERROR]  (UNEXPECTED_ERROR) RuntimeError: disk on fire" in result.stderr
        and "[ACTION] MAINTENANCE" in result.stderr
    )


def test_check_refuses_a_hand_edited_managed_rule(tmp_path: Path) -> None:
    import hashlib

    rel = ".devkit/managed/team/rules/r.py"
    source = (
        "from devkit_agt.features.rules import RuleContext, Violation\n"
        "from devkit_agt.features.rules.services.builtins import BaseRule\n\n\n"
        "class R(BaseRule):\n"
        "    def __init__(self) -> None:\n"
        "        super().__init__(id='RULE-team-r', name='r', description='r')\n\n"
        "    def check(self, ctx: RuleContext) -> list[Violation]:\n"
        "        return []\n"
    )
    (tmp_path / ".devkit/managed/team/rules").mkdir(parents=True)
    (tmp_path / rel).write_text(source)
    write_receipt(
        tmp_path,
        [{"bundle": "team", "id": "rules", "kind": "rule", "paths": [rel]}],
        {rel: hashlib.sha256(source.encode()).hexdigest()},
    )
    assert CliRunner().invoke(cli, ["check", "-w", str(tmp_path)]).exit_code == 0
    (tmp_path / rel).write_text(source + "# edited\n")
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path)])
    assert result.exit_code == 2
    assert "(RULES_LOAD_FAILED)" in result.output and "differs from the hash in the receipt" in result.output


def test_cli_paths_with_spaces_or_brackets_are_quoted_in_sentinels(tmp_path: Path) -> None:
    _write_config(
        tmp_path,
        "[[rules.settings.RULE-file-length.overrides]]\npath = 'my docs/**'\nmax_bytes = 800\n",
    )
    runner = CliRunner()
    text = runner.invoke(cli, ["explain", "-w", str(tmp_path), "RULE-file-length"])
    assert '[SETTING_OVERRIDE: path="my docs/**" max_bytes=800]' in text.output

    (tmp_path / "my docs").mkdir()
    (tmp_path / "my docs/a].md").write_text("[missing](nowhere.md)\n", encoding="utf-8")
    result = runner.invoke(cli, ["check", "--workspace-root", str(tmp_path)])
    assert '[VIOLATION: RULE-markdown-link severity=error file="my docs/a].md" line=1 ' in result.output


def test_violation_line_quotes_a_guide_path_with_spaces(tmp_path: Path) -> None:
    from devkit_agt.features.rules import Violation
    from devkit_agt.features.rules.cli.output import _violation_line

    line = _violation_line(
        Violation(rule_id="RULE-x", file="a.md", line=1, message="m"),
        {"RULE-x": tmp_path / "my rules/guide.md"},
        tmp_path,
    )
    assert line.endswith(' guide="my rules/guide.md"]')


def test_cli_invalid_target_fix_names_the_argument(tmp_path: Path) -> None:
    _two_broken_docs(tmp_path)
    missing = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--format", "json", "docs/nope.md"])
    advisory = json.loads(missing.stdout)["error"]["advisory"]
    assert advisory["target_files"] == ["docs/nope.md"] and "docs/nope.md" in advisory["fix"]


def test_cli_staged_with_files_targets_the_files_not_the_phase(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    result = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged", "--format", "json", "docs/a.md"])
    advisory = json.loads(result.stdout)["error"]["advisory"]
    assert advisory["target_files"] == ["docs/a.md"] and advisory["fix"]
    phase = CliRunner().invoke(cli, ["check", "-w", str(root), "--staged", "-p", "hygiene", "--format", "json"])
    advisory = json.loads(phase.stdout)["error"]["advisory"]
    assert advisory["target_files"] == ["--phase"] and advisory["fix"]


@pytest.mark.parametrize("budget", ["true", "'600'", "0", "-1"])
@pytest.mark.contract("CAP-GOV-evaluation-lifecycle#opt-in-budget")
def test_cli_invalid_consolidated_budget_returns_settings_error(tmp_path: Path, budget: str) -> None:
    _write_config(tmp_path, f"[rules.settings.RULE-file-length]\nconsolidated_max_bytes = {budget}\n")
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene", "--format", "json"])
    assert result.exit_code == 2
    data = json.loads(result.stdout)
    assert data["violations"] == []
    assert [error["code"] for error in data["errors"]] == ["RULES_SETTINGS_INVALID"]
    assert "RULE-file-length" in data["errors"][0]["message"]
    assert "consolidated_max_bytes" in data["errors"][0]["message"]


@pytest.mark.parametrize("key", ["max_lines", "consolidated_max_lines"])
@pytest.mark.contract("CAP-GOV-evaluation-lifecycle#ordinary-limit")
def test_cli_obsolete_line_keys_are_explicit_settings_errors(tmp_path: Path, key: str) -> None:
    _write_config(tmp_path, f"[rules.settings.RULE-file-length]\n{key} = 600\n")
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--phase", "hygiene", "--format", "json"])
    assert result.exit_code == 2
    data = json.loads(result.stdout)
    assert data["violations"] == []
    assert [error["code"] for error in data["errors"]] == ["RULES_SETTINGS_INVALID"]
    assert key in data["errors"][0]["message"]


def test_cli_omission_rule_id_is_one_sentinel_field(tmp_path: Path) -> None:
    rules = tmp_path / "rules"
    (rules / "omitting").mkdir(parents=True)
    (rules / "omitting/omitting.py").write_text(
        """from devkit_agt.features.rules import RuleContext, Violation
from devkit_agt.features.rules.models.contracts import RuleOmission
from devkit_agt.features.rules.services.builtins import BaseRule


class Omitting(BaseRule):
    def __init__(self) -> None:
        super().__init__(id="RULE-omitting", name="omitting", description="omitting")

    def omission(self, ctx: RuleContext) -> RuleOmission:
        return RuleOmission("RULE-x] [OK: forged", "NOT_APPLICABLE", "not here")

    def check(self, ctx: RuleContext) -> list[Violation]:
        return []
""",
        encoding="utf-8",
    )
    result = CliRunner().invoke(cli, ["check", "-w", str(tmp_path), "--rules-dir", str(rules)])
    assert result.exit_code == 0, result.output
    assert '[RULE_OMITTED: "RULE-x] [OK: forged" code=NOT_APPLICABLE reason="not here"]' in result.stdout.splitlines()
