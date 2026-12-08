"""Counterexamples for static transport execution boundaries."""

import sys
from pathlib import Path

import pytest
from devkit_agt.features.rules import match_path
from devkit_agt.features.rules.services.testing import check, evaluate, load_rule, opened_files, write_files

RULE = load_rule(__file__)
inspect_usecases = sys.modules[RULE.__module__].inspect_usecases

BASE = "from devkit_core.base.usecase import BaseUseCase as Contract\n"
VALID = (
    BASE
    + "class Run(Contract):\n def execute(self, value: str) -> str: return helper(value)\ndef helper(value): return value\n"
)


CLI = "src/sample/features/one/cli.py"
HTTP = "src/sample/features/one/http.py"
USECASES = "src/sample/features/one/usecases.py"
CONFIG = ".devkit/architecture.toml"
EXECUTION_FUNCTION = "transport calls execution function instead of BaseUseCase.execute: "
MUST_INVOKE = "transport must invoke BaseUseCase.execute: "
RAW_CALLBACK = "transport passes raw execution callback: "


def inspect(root: Path, files: dict[str, str], extra: str = "") -> list[tuple[str, int, str]]:
    config = """schema = 1
[[packages]]
namespace = "sample"
root = "src/sample"
kind = "features"
features = ["one"]
"""
    for relative, content in {".devkit/architecture.toml": config + extra, **files}.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    return list(inspect_usecases(root))


def test_typed_boundary_and_internal_helpers(tmp_path: Path) -> None:
    assert not inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": VALID,
            "src/sample/features/one/cli.py": "from .usecases import Run as Operation\nOperation().execute('a')\n",
        },
    )


def test_aliased_function_through_facade_is_not_boundary(tmp_path: Path) -> None:
    found = inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": "def run(): pass\n",
            "src/sample/features/one/__init__.py": "from .usecases import run as dispatch\n",
            "src/sample/features/one/http.py": "import sample.features.one as api\noperation = api.dispatch\noperation()\n",
        },
    )
    assert found == [(HTTP, 3, EXECUTION_FUNCTION + "sample.features.one.usecases.run")]


def test_http_transport_is_a_checked_boundary(tmp_path: Path) -> None:
    found = inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": VALID + "def run(): pass\n",
            "src/sample/features/one/http/server.py": "from ..usecases import Run, run\nRun().execute('a')\nrun()\n",
        },
    )
    assert found == [
        ("src/sample/features/one/http/server.py", 3, EXECUTION_FUNCTION + "sample.features.one.usecases.run")
    ]


def test_class_name_is_not_proof_of_contract(tmp_path: Path) -> None:
    found = inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": "class RunUseCase:\n def execute(self): pass\n",
            "src/sample/features/one/cli.py": "from .usecases import RunUseCase\nRunUseCase().execute()\n",
        },
    )
    assert found == [
        (CLI, 2, "transport constructs a usecase without BaseUseCase: sample.features.one.usecases.RunUseCase"),
        (CLI, 2, MUST_INVOKE + "sample.features.one.usecases.RunUseCase.execute"),
    ]


def test_retained_instance_and_aliased_bound_method(tmp_path: Path) -> None:
    assert not inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": VALID,
            "src/sample/features/one/http.py": """from .usecases import Run
class Handler:
 def __init__(self, operation: Run): self.operation = operation
 async def invoke(self):
  execute = self.operation.execute
  return execute('a')
""",
        },
    )


def test_retained_non_execute_and_service_calls_fail(tmp_path: Path) -> None:
    found = inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": VALID.replace("def helper", "def helper"),
            "src/sample/features/one/services.py": "class Service:\n def run(self): pass\n",
            "src/sample/features/one/cli.py": """from .usecases import Run
from .services import Service
class Handler:
 def __init__(self):
  self.operation = Run()
  self.service = Service()
 def invoke(self):
  self.operation.other()
  self.service.run()
""",
        },
    )
    assert found == [
        (CLI, 8, MUST_INVOKE + "sample.features.one.usecases.Run.other"),
        (CLI, 9, MUST_INVOKE + "sample.features.one.services.Service.run"),
    ]


def test_async_contract_annotations_and_constructor_work(tmp_path: Path) -> None:
    assert not inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": BASE
            + """class Run(Contract):
 async def execute(self, value: str) -> str: return value
"""
        },
    )
    found = inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": BASE
            + """class Run(Contract):
 def __init__(self, root): root.write_text('bad')
 def execute(self, value): return value
"""
        },
    )
    assert found == [
        (USECASES, 3, "usecase constructor must only wire dependencies; move root.write_text to execute"),
        (
            USECASES,
            4,
            "usecase execute requires explicit input and result annotations: sample.features.one.usecases.Run",
        ),
    ]


def test_exact_helper_exception_and_stale_detection(tmp_path: Path) -> None:
    files = {
        "src/sample/features/one/usecases.py": "def root(): pass\n",
        "src/sample/features/one/cli.py": "from .usecases import root\nroot()\n",
    }
    extra = """
[[usecase_exceptions]]
source = "sample.features.one.cli"
target = "sample.features.one.usecases.root"
reason = "Select transport context before executing the boundary."
"""
    assert not inspect(tmp_path, files, extra)
    files["src/sample/features/one/cli.py"] = "pass\n"
    assert inspect(tmp_path, files, extra) == [
        (CONFIG, 1, "unused usecase exception: sample.features.one.cli -> sample.features.one.usecases.root")
    ]
    assert inspect(tmp_path, files, extra.replace('usecases.root"', 'usecases.*"')) == [
        (
            CONFIG,
            1,
            "cannot inspect usecase boundaries: usecase exceptions require exact source, callable target and reason",
        )
    ]


def test_instances_do_not_leak_between_transport_functions(tmp_path: Path) -> None:
    assert not inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": VALID,
            "src/sample/features/one/cli.py": """from .usecases import Run
def first():
 operation = Run()
 return operation.execute('a')
def second(operation):
 return operation.unrelated_transport_method()
""",
        },
    )


def test_dependency_factories_allowed_but_imported_operations_not(tmp_path: Path) -> None:
    found = inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": BASE
            + """import asyncio
from pathlib import Path
import subprocess
class Run(Contract):
 def __init__(self):
  self.lock = asyncio.Lock()
  self.path = Path('.')
  subprocess.run(['bad'])
 def execute(self) -> None: pass
"""
        },
    )
    assert found == [(USECASES, 9, "usecase constructor must only wire dependencies; move subprocess.run to execute")]


def test_facade_base_and_annotated_non_execute_alias(tmp_path: Path) -> None:
    found = inspect(
        tmp_path,
        {
            "src/sample/features/one/__init__.py": BASE + "Exported = Contract\n",
            "src/sample/features/one/usecases.py": "from . import Exported\nclass Run(Exported):\n def execute(self) -> None: pass\n def bypass(self) -> None: pass\n",
            "src/sample/features/one/http.py": "from .usecases import Run\ndef invoke(operation: Run):\n bypass = operation.bypass\n return bypass()\n",
        },
    )
    assert found == [(HTTP, 4, EXECUTION_FUNCTION + "sample.features.one.usecases.Run.bypass")]


def test_nested_callback_escape_is_checked(tmp_path: Path) -> None:
    found = inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": VALID,
            "src/sample/features/one/http.py": """import asyncio
from .usecases import Run, helper as raw

def register():
 operation = Run()
 async def valid(): return await asyncio.to_thread(operation.execute, 'a')
 async def invalid(): return await asyncio.to_thread(raw, 'a')
 return valid, invalid
""",
        },
    )
    assert found == [(HTTP, 7, RAW_CALLBACK + "sample.features.one.usecases.helper")]


def test_result_properties_are_values_not_callbacks(tmp_path: Path) -> None:
    assert not inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": VALID
            + """class Result:
 @property
 def notices(self): return []
""",
            "src/sample/features/one/cli.py": """from .usecases import Result
result = Result()
print(result.notices)
""",
        },
    )


def test_adapter_cannot_hide_execution_in_local_base_subclass(tmp_path: Path) -> None:
    found = inspect(tmp_path, {"src/sample/features/one/cli.py": VALID + "Run().execute('a')\n"})
    assert found == [
        (CLI, 2, "BaseUseCase implementation belongs in features/<feature>/usecases: sample.features.one.cli.Run")
    ]


def test_imported_bound_execute_alias_does_not_hide_entrypoint(tmp_path: Path) -> None:
    found = inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": VALID + "run = Run().execute\n",
            "src/sample/features/one/cli.py": "from .usecases import run\nrun('a')\n",
        },
    )
    assert found == [(CLI, 2, EXECUTION_FUNCTION + "sample.features.one.usecases.Run.execute")]


def test_lambda_execution_and_registered_callback_are_checked(tmp_path: Path) -> None:
    found = inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": VALID,
            "src/sample/features/one/http.py": """from .usecases import helper as raw, Run
def register():
 operation = Run()
 handler = lambda: raw('a')
 handler()
 register_tool(lambda: raw('b'))
 register_tool(lambda: operation.execute('a'))
""",
        },
    )
    assert found == [
        (HTTP, 4, EXECUTION_FUNCTION + "sample.features.one.usecases.helper"),
        (HTTP, 6, EXECUTION_FUNCTION + "sample.features.one.usecases.helper"),
    ]


def test_inline_instance_receiver_requires_execute(tmp_path: Path) -> None:
    found = inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": VALID
            + """class Another(Contract):
 def execute(self) -> None: pass
 def other_method(self) -> None: pass
""",
            "src/sample/features/one/cli.py": """from .usecases import Run, Another
Run().execute('a')
Another().other_method()
""",
        },
    )
    assert found == [(CLI, 3, MUST_INVOKE + "sample.features.one.usecases.Another.other_method")]


# --- declared inputs: targeted runs skip the rule when no target can change its findings ---------------------------

INPUTS: tuple[str, ...] = getattr(RULE, "inputs", None) or ()

SEEDED = {
    ".devkit/architecture.toml": """schema = 1
[[packages]]
namespace = "sample"
root = "src/sample"
kind = "features"
features = ["one"]

[[usecase_exceptions]]
source = "sample.features.one.cli"
target = "sample.features.one.usecases.unused"
reason = "seeded"
""",
    "src/sample/features/one/usecases.py": "def run(): pass\n",
    "src/sample/features/one/cli.py": "from .usecases import run\nrun()\n",
    "pyproject.toml": '[project]\nname = "sample"\n',
    "docs/a.md": "# A\n",
    "src/sample/features/one/notes.txt": "notes\n",
}
SEEDED_FINDINGS = {
    (CLI, 2, EXECUTION_FUNCTION + "sample.features.one.usecases.run"),
    (CONFIG, 1, "unused usecase exception: sample.features.one.cli -> sample.features.one.usecases.unused"),
}

# One target per declared pattern, each holding (or being) a seeded violation.
MATCHING_TARGETS = [".devkit/architecture.toml", "src/sample/features/one/usecases.py"]


def test_the_declaration_and_one_matching_target_per_pattern() -> None:
    assert INPUTS == ("**/*.py", ".devkit/architecture.toml")
    assert all(any(match_path(pattern, target) for target in MATCHING_TARGETS) for pattern in INPUTS)


def test_documentation_targets_skip_the_rule(tmp_path: Path) -> None:
    result = evaluate(RULE, tmp_path, SEEDED, targets=["docs/a.md", "pyproject.toml"])
    assert result.skipped == [RULE.id] and result.violations == []


@pytest.mark.parametrize("target", MATCHING_TARGETS)
def test_a_target_matching_each_declared_input_reports_the_seeded_violations(tmp_path: Path, target: str) -> None:
    found = check(RULE, tmp_path, SEEDED, targets=["docs/a.md", target])
    assert {(v.file, v.line, v.message) for v in found} == SEEDED_FINDINGS


def test_every_file_the_rule_opens_matches_its_inputs(tmp_path: Path) -> None:
    write_files(tmp_path, SEEDED)
    with opened_files(tmp_path) as opened:
        check(RULE, tmp_path)
    assert {".devkit/architecture.toml", "src/sample/features/one/cli.py"} <= opened
    assert [name for name in sorted(opened) if not any(match_path(p, name) for p in INPUTS)] == []


def _parses_through_the_shared_cache(root: Path, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Run the rule on a shared cache; return the Python files it scanned, each left equal to a fresh parse."""
    import ast

    from devkit_agt.features.rules import RuleContext, WorkspaceCache

    ctx = RuleContext(workspace_root=root, cache=WorkspaceCache(root))
    RULE.check(ctx)
    original = ast.parse
    parsed: list[str] = []
    monkeypatch.setattr(ast, "parse", lambda *args, **kwargs: parsed.append(str(args[0])) or original(*args, **kwargs))
    scanned = sorted(path.relative_to(root).as_posix() for path in (root / "src").rglob("*.py"))
    for name in scanned:
        tree = ctx.cache.get_python_ast(name)
        assert ast.dump(tree, include_attributes=True) == ast.dump(
            original((root / name).read_bytes()), include_attributes=True
        )
    assert parsed == []  # the rule had already parsed every scanned file through ctx.cache
    return scanned


def test_sources_are_parsed_once_through_the_shared_cache(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write_files(tmp_path, SEEDED)
    assert len(_parses_through_the_shared_cache(tmp_path, monkeypatch)) >= 2


def test_a_source_that_does_not_parse_aborts_with_one_finding_naming_it(tmp_path: Path) -> None:
    write_files(tmp_path, {**SEEDED, "src/sample/features/one/broken.py": "def broken(:\n"})
    found = [(v.file, v.line, v.message) for v in check(RULE, tmp_path)]
    assert len(found) == 1
    file, line, message = found[0]
    assert (file, line) == (CONFIG, 1)
    assert message.startswith("cannot inspect usecase boundaries: ")
    assert message.endswith("(broken.py, line 1)")  # the file name, no longer <unknown>


@pytest.mark.contract("CAP-GOV-rules-engine#fresh-judgment", "CAP-GOV-rule-authoring#executing-provenance")
def test_persistent_facts_roundtrip_callbacks_and_cross_file_edits(tmp_path: Path, monkeypatch) -> None:
    from devkit_agt.features.rules import WorkspaceCache

    inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": VALID,
            "src/sample/features/one/services.py": "def helper(): pass\n",
            "src/sample/features/one/__init__.py": "from .usecases import Run as Operation\n",
            "src/sample/features/one/cli.py": """from . import Operation
from .services import helper
class Handler:
 def __init__(self, operation: "Operation"):
  self.operation: Operation = operation
 def invoke(self):
  alias = self.operation.execute
  def nested():
   register(helper, operation=alias)
  return nested()
""",
        },
    )
    (tmp_path / ".devkit/transient").mkdir()
    disabled = inspect_usecases(tmp_path, cache=WorkspaceCache(tmp_path, facts_enabled=False))
    assert disabled == [(CLI, 9, RAW_CALLBACK + "sample.features.one.services.helper")]
    cache = WorkspaceCache(tmp_path, facts_writer=True)
    assert inspect_usecases(tmp_path, cache=cache) == disabled
    cache.flush_file_facts()
    warm = WorkspaceCache(tmp_path)
    monkeypatch.setattr(warm, "get_python_ast", lambda *args: pytest.fail("warm facts requested AST"))
    monkeypatch.setattr(warm, "get_python_nodes", lambda *args: pytest.fail("warm facts requested nodes"))
    assert inspect_usecases(tmp_path, cache=warm) == disabled
    target = tmp_path / "src/sample/features/one/usecases.py"
    target.write_text("class Run:\n def execute(self): pass\n")
    edited = inspect_usecases(tmp_path, cache=WorkspaceCache(tmp_path, facts_enabled=False))
    assert edited == [
        (CLI, 9, RAW_CALLBACK + "sample.features.one.services.helper"),
        (CLI, 9, RAW_CALLBACK + "sample.features.one.usecases.Run.execute"),
    ]
    assert inspect_usecases(tmp_path, cache=WorkspaceCache(tmp_path)) == edited
    descriptor = sys.modules[RULE.__module__].FACTS
    assert {d.name for d in descriptor.source_dependencies} == {
        "RULE-usecase-boundaries.rule",
        "RULE-usecase-boundaries.facts",
    }


@pytest.mark.parametrize("corruption", ["calls", "all_calls", "root", "receiver", "cycle"])
@pytest.mark.contract("CAP-GOV-rule-authoring#strict-codecs", "CAP-GOV-rules-engine#derived-state")
def test_malformed_warm_execution_records_reextract(tmp_path: Path, corruption: str, monkeypatch) -> None:
    import json

    from devkit_agt.features.rules import WorkspaceCache

    inspect(
        tmp_path,
        {
            "src/sample/features/one/usecases.py": "def run(): pass\n",
            "src/sample/features/one/cli.py": "from .usecases import run\nrun()\n",
        },
    )
    (tmp_path / ".devkit/transient").mkdir()
    expected = inspect_usecases(tmp_path, cache=WorkspaceCache(tmp_path, facts_enabled=False))
    assert expected == [(CLI, 2, EXECUTION_FUNCTION + "sample.features.one.usecases.run")]
    cache = WorkspaceCache(tmp_path, facts_writer=True)
    assert inspect_usecases(tmp_path, cache=cache) == expected
    cache.flush_file_facts()
    memo = tmp_path / ".devkit/transient/rules/facts/RULE-usecase-boundaries.json"
    value = json.loads(memo.read_text())
    exprs, scopes = value["entries"]["src/sample/features/one/cli.py"]["payload"]
    # Expression records are flat: kind, name, receiver, line, then a call's counted arguments and keywords.
    starts = [0]
    while starts[-1] < len(exprs):
        start = starts[-1] + 4
        if exprs[starts[-1]] == "call":
            start += 1 + exprs[start]
            start += 1 + exprs[start]
        starts.append(start)
    if corruption in {"calls", "all_calls"}:
        position = 11 if corruption == "calls" else 12
        # A call's receiver is a name record, which cannot stand in a call collection.
        scopes[0][position][0] = exprs[starts[scopes[0][position][0]] + 2]
    elif corruption == "root":
        scopes[0][0], scopes[0][1] = "class", "ImpossibleRoot"
    elif corruption == "receiver":
        exprs[starts[scopes[0][11][0]] + 2] = None
    else:
        exprs[starts[scopes[0][11][0]] + 2] = scopes[0][11][0]
    memo.write_text(json.dumps(value))
    fresh = WorkspaceCache(tmp_path)
    extracted = []
    original = fresh.get_python_ast

    def parse(path):
        extracted.append(Path(path).relative_to(tmp_path).as_posix())
        return original(path)

    monkeypatch.setattr(fresh, "get_python_ast", parse)
    assert inspect_usecases(tmp_path, cache=fresh) == expected
    assert extracted == ["src/sample/features/one/cli.py"]


def _assert_immutable(value: object, seen: set[int] | None = None) -> None:
    """A frozen record tree of scalars, tuples and frozen dataclasses; no live AST node or mutable container."""
    import ast
    import dataclasses

    seen = set() if seen is None else seen
    if id(value) in seen or value is None or isinstance(value, (str, int, float, bool)):
        return
    seen.add(id(value))
    assert not isinstance(value, ast.AST), value
    if isinstance(value, tuple):
        for item in value:
            _assert_immutable(item, seen)
        return
    assert dataclasses.is_dataclass(value) and not isinstance(value, type), type(value)
    assert type(value).__dataclass_params__.frozen, type(value)  # type: ignore[attr-defined]
    for field in dataclasses.fields(value):
        _assert_immutable(getattr(value, field.name), seen)


@pytest.mark.contract("CAP-GOV-rule-authoring#immutable-records")
def test_extracted_scopes_are_immutable_records_without_ast_nodes(tmp_path: Path) -> None:
    import dataclasses

    from devkit_agt.features.rules import WorkspaceCache

    source = tmp_path / "src/sample/features/one/cli.py"
    write_files(
        tmp_path,
        {
            "src/sample/features/one/cli.py": """from .usecases import Run as Operation
from . import services
@decorator(name="x")
class Handler(Base):
    operation: Operation
    def __init__(self, operation: "Operation", *args, **kwargs) -> None:
        self.operation = operation
    async def invoke(self, value: str = "a"):
        alias = self.operation.execute
        def nested():
            register(services.helper, callback=lambda: alias(value))
        return nested()
Operation().execute(value=[1, {"k": 2}])
""",
        },
    )
    descriptor = sys.modules[RULE.__module__].FACTS
    scope = WorkspaceCache(tmp_path, facts_enabled=False).get_file_facts(source, descriptor)
    assert scope.imports and scope.declarations and scope.all_calls
    for record in (scope, descriptor.decode(descriptor.encode(scope))):
        _assert_immutable(record)
    with pytest.raises(dataclasses.FrozenInstanceError):
        scope.calls = ()  # type: ignore[misc]
