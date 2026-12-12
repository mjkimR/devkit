"""Run the installed CLI with a temporary home, project traps and an isolated acpx double."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

_DEVKIT = Path(sys.executable).with_name("devkit")
_LAUNCHERS = ("pi-acp", "pi", "codex-acp", "codex", "claude-agent-acp", "agy")
# Observe even failed peers. Supply adversarial files for the double's stale-path report.
_RUNTIME = """\
import { appendFileSync, symlinkSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { createAcpRuntime as createDouble } from "./runtime.mjs";

export function createAcpRuntime(options) {
  const runtime = createDouble(options);
  const start = runtime.startTurn;
  runtime.startTurn = (input) => {
    const { HOME, DISPATCH_OUTPUT_DIR: output } = process.env;
    const { text, attachments } = input;
    appendFileSync(join(HOME, "turns"), JSON.stringify({text, attachments, output}) + "\\n");
    if (text === "linked" || text === "oversized") {
      const path = join(output, "output.txt");
      if (text === "linked") symlinkSync(join(HOME, "turns"), path);
      else writeFileSync(path, Buffer.alloc(8 * 1024 * 1024 + 1));
      return start({...input, text: "stale"});
    }
    return start(input);
  };
  return runtime;
}
"""


def _trap(path: Path) -> None:
    path.write_text('#!/bin/sh\necho called >> "$HOME/trap"\nexit 99\n')
    path.chmod(0o755)


class Peer:
    def __init__(self, home: Path) -> None:
        self.home = home.resolve()
        self.project = self.home / "project"
        self.project.mkdir()
        self.bin = self.home / "trusted bin"
        self.bin.mkdir()
        for command in (*_LAUNCHERS, "node", "acpx", "npx"):
            _trap(self.project / command)
        self.env = {
            "HOME": str(self.home),
            "PATH": str(self.project),
            "PI_ACP_PI_COMMAND": str(self.project / "pi"),
            "CODEX_PATH": str(self.project / "codex"),
            "NODE_OPTIONS": "--require=private-marker",
            "ACPX_AUTH_TOKEN": "private-marker",
        }

    def install(self) -> None:
        node = shutil.which("node")
        if not node:
            pytest.skip("optional Node is absent")
        version = subprocess.check_output([node, "--version"], text=True).strip().removeprefix("v")
        if tuple(map(int, version.split("."))) < (22, 13, 0):
            pytest.skip("dispatch requires Node >=22.13")
        (self.bin / "node").symlink_to(Path(node).resolve())
        for launcher in _LAUNCHERS:
            _trap(self.bin / launcher)
        package = self.home / "lib/node_modules/acpx"
        dist = package / "dist"
        dist.mkdir(parents=True)
        metadata = {
            "name": "acpx",
            "version": "0.24.0",
            "type": "module",
            "bin": {"acpx": "dist/cli.js"},
            "exports": {"./runtime": "./dist/runtime.js"},
        }
        (package / "package.json").write_text(json.dumps(metadata))
        _trap(dist / "cli.js")
        (self.bin / "acpx").symlink_to(dist / "cli.js")
        shutil.copyfile(Path(__file__).with_name("runtime.mjs"), dist / "runtime.mjs")
        (dist / "runtime.js").write_text(_RUNTIME)
        config = self.home / ".config/devkit/dispatch.toml"
        config.parent.mkdir(parents=True)
        config.write_text(
            f"bin_dirs = [{json.dumps(str(self.bin))}]\n"
            '[profiles.visual]\nagent = "pi"\nmodel = "vision"\n'
            '[presets.review]\nagents = ["@visual", "claude", "codex"]\n'
        )

    def turns(self) -> list[dict[str, Any]]:
        path = self.home / "turns"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    @contextmanager
    def start(self, *args: str) -> Iterator[subprocess.Popen[str]]:
        with subprocess.Popen(
            [_DEVKIT, "dispatch", *args],
            cwd=self.project,
            env=self.env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        ) as process:
            try:
                yield process
            finally:
                if process.poll() is None:
                    process.kill()
                assert not (self.home / "trap").exists()

    def output(self, *args: str, exit_code: int = 0) -> str:
        with self.start(*args) as process:
            stdout, stderr = process.communicate(timeout=15)
            assert "private-marker" not in stdout + stderr
            assert process.returncode == exit_code, (stdout, stderr)
            return stdout

    def call(self, *args: str, exit_code: int = 0) -> dict[str, Any]:
        report: dict[str, Any] = json.loads(self.output(*args, "--format", "json", exit_code=exit_code))
        if exit_code == 2:
            assert report["error"]["code"].startswith("DISPATCH_")
        else:
            assert "notices" in report and bool(report["errors"]) == (exit_code == 1)
        return report
