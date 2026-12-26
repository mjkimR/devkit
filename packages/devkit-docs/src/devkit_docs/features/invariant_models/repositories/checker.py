"""Find the pinned checker file and Java before a run; nothing here downloads."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
from pathlib import Path

from devkit_docs.features.invariant_models.models.pin import HOME, TABLE, CheckerPin

JAVA = "java"
PROBE_SECONDS = 30


def checker_path(root: Path, pin: CheckerPin) -> Path:
    """The checker file of ``pin``: below the home directory for ``~/...``, else below ``root``."""
    if pin.path.startswith(HOME):
        return Path.home() / pin.path.removeprefix(HOME)
    return root.resolve() / pin.path


def checker_problem(root: Path, pin: CheckerPin) -> tuple[str, str] | None:
    """What is wrong with the checker file of ``pin`` and its setup, or ``None`` when its SHA-256 matches."""
    setup = f"put the TLA+ tools {pin.version} (tla2tools.jar) with the pinned SHA-256 at {pin.path}"
    try:
        with checker_path(root, pin).open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
    except FileNotFoundError:
        return f"the checker file {pin.path} is missing", setup
    except (OSError, RuntimeError) as exc:  # RuntimeError: no home directory, or a loop of links
        return f"the checker file {pin.path} cannot be read: {exc}", setup
    if actual != pin.sha256:
        return (
            f"the checker file {pin.path} has the SHA-256 {actual}, not the pinned {pin.sha256}",
            f"{setup}, or correct {TABLE} of .devkit/config.toml",
        )
    return None


def find_java() -> tuple[str | None, str]:
    """The ``java`` on ``PATH`` that starts, and why there is none (empty when there is one). macOS ships a ``java``
    that only fails, so the program is started once."""
    program = shutil.which(JAVA)
    if program is None:
        return None, "Java is missing: no java on PATH"
    try:
        probe = subprocess.run(
            [program, "-version"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=PROBE_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return None, f"Java cannot start: {program} -version gave no answer in {PROBE_SECONDS} seconds"
    except OSError as exc:
        return None, f"Java cannot start: {program}: {exc.strerror or exc}"
    if probe.returncode != 0:
        lines = probe.stdout.decode("utf-8", errors="replace").split("\n")
        reason = next((line.strip() for line in lines if line.strip()), "no output")
        return None, f"Java cannot start: {program} -version exited {probe.returncode}: {reason}"
    return program, ""
