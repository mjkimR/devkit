"""A workspace with a modelled invariant document and a stand-in for ``java``, so no test needs Java or the checker.

The stand-in does what the ``.cfg`` file of its run says in a ``FAKE`` comment (``fake``) and logs its arguments and
working directory, so a test sees each start.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from devkit_agt.features.rules.services.testing import write_files
from devkit_dist.cli import cli

JAR = b"the checker"
MODEL = "docs/direction/invariants/shop/INV-order-owner/model"
DOCUMENT = "docs/direction/invariants/shop/INV-order-owner.md"
CONFIG = ".devkit/config.toml"
PIN = f"""[tool.docs.models]
path = "tools/checker.jar"
version = "1.7.4"
sha256 = "{hashlib.sha256(JAR).hexdigest()}"
"""
TEXT = """---
id: INV-order-owner
title: Order ownership
status: active
summary: "Who owns an order."
area: shop
aliases: [INV-order-holder]
---
# [INV-order-owner] Order ownership

## 1. Subject

An order is open or owned.

## 2. Rules

1. **One owner**: An order MUST have at most one owner.
2. **Named owner**: An owner MUST have a name.
"""
MANIFEST = """[rules]
model = ["INV-order-owner#one-owner"]
uncovered = ["INV-order-owner#named-owner"]

[[run]]
config = "Holds.cfg"
module = "Orders"
expect = "holds"

[[run]]
config = "Broken.cfg"
module = "Orders"
expect = "invariant"
violates = "OneOwner"

[[run]]
config = "Stuck.cfg"
module = "Orders"
expect = "temporal"
"""

HOLDS = (0, "Model checking completed. No error has been found.")
INVARIANT = (12, "Error: Invariant OneOwner is violated.")
TEMPORAL = (13, "Error: Temporal properties were violated.")

_JAVA = r"""#!{python} -I
import json, os, sys, time
from pathlib import Path
if sys.argv[1:] == ["-version"]:
    print(os.environ.get("FAKE_JAVA_PROBE", "openjdk"))
    sys.exit(1 if "FAKE_JAVA_PROBE" in os.environ else 0)
options = sys.argv[1:]
config = options[options.index("-config") + 1]
with open(os.environ["FAKE_JAVA_LOG"], "a") as log:
    log.write(json.dumps({{"pid": os.getpid(), "cwd": os.getcwd(), "argv": options, "files": sorted(os.listdir())}}) + "\n")
does = json.loads(Path(config).read_text().split("FAKE ", 1)[1].split("\n", 1)[0])
Path("Orders_TTrace_1.tla").write_text("left beside the module")
Path(options[options.index("-metadir") + 1], "states").write_text("states")
for path, text in does["writes"].items():
    Path(path).write_text(text)
print("TLC2 Version 2.19", flush=True)
time.sleep(does["sleep"])
print(does["output"])
sys.exit(does["exit"])
"""


def fake(
    result: tuple[int, str], *, sleep: float = 0, writes: dict[str, str] | None = None, properties: int = 0
) -> str:
    """The text of a ``.cfg`` file whose run ends with ``result`` after ``sleep`` seconds and writes ``writes``."""
    does = {"exit": result[0], "output": result[1], "sleep": sleep, "writes": writes or {}}
    listed = "".join(f"PROPERTY P{number}\n" for number in range(properties))
    return f"\\* FAKE {json.dumps(does)}\nSPECIFICATION Spec\n{listed}"


FILES: dict[str, str | bytes] = {
    CONFIG: PIN,
    "tools/checker.jar": JAR,
    DOCUMENT: TEXT,
    f"{MODEL}/model.toml": MANIFEST,
    f"{MODEL}/Orders.tla": '---- MODULE Orders ----\nRules == {"one-owner"}\n====\n',
    f"{MODEL}/Holds.cfg": fake(HOLDS),
    f"{MODEL}/Broken.cfg": fake(INVARIANT),
    f"{MODEL}/Stuck.cfg": fake(TEMPORAL, properties=1),
}


@dataclass
class Project:
    root: Path
    log: Path
    temporary: Path

    def write(self, name: str, text: str | bytes) -> None:
        """Write the model file ``name``, or a workspace path when it holds a ``/``."""
        write_files(self.root, {name if "/" in name else f"{MODEL}/{name}": text})

    def replace(self, path: str, old: str, new: str) -> None:
        target = self.root / path
        text = target.read_text(encoding="utf-8")
        assert old in text
        target.write_text(text.replace(old, new), encoding="utf-8")

    def check(self, *args: str) -> Result:
        document = [] if args and args[0].startswith("INV-") else ["INV-order-owner"]
        return CliRunner().invoke(cli, ["docs", "model", "check", *document, *args, "-w", str(self.root)])

    def starts(self) -> list[dict[str, object]]:
        """The logged starts of a configuration, in start order."""
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    @property
    def record(self) -> Path:
        return self.root / MODEL / "record.json"

    def snapshot(self) -> dict[str, bytes]:
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Project:
    root, bin_directory, temporary = tmp_path / "work", tmp_path / "bin", tmp_path / "tmp"
    for directory in (root, bin_directory, temporary):
        directory.mkdir()
    java = bin_directory / "java"
    java.write_text(_JAVA.format(python=sys.executable))
    java.chmod(0o755)
    monkeypatch.setenv("PATH", str(bin_directory))
    monkeypatch.setenv("FAKE_JAVA_LOG", str(tmp_path / "starts"))
    monkeypatch.setattr("tempfile.tempdir", str(temporary))
    write_files(root, FILES)
    return Project(root, tmp_path / "starts", temporary)


@pytest.fixture
def option(project: Project) -> Callable[[dict[str, object], str], str]:
    """The value after a TLC option of a logged start."""

    def value(start: dict[str, object], name: str) -> str:
        argv = start["argv"]
        assert isinstance(argv, list)
        return str(argv[argv.index(name) + 1])

    return value
