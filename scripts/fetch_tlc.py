"""Fetch the TLA+ checker (TLC) that `[tool.docs.models]` of .devkit/config.toml pins, verified by SHA-256.

Usage: fetch_tlc.py

The pin holds `path` (workspace-relative or starting with `~/`), `version` and `sha256`; this script keeps no copy of
them. A file with the pinned hash is left alone without network access, so the script is cheap to rerun. Any other
file is replaced only after a complete download has the pinned hash; until then the target stays as it was.
"""

from __future__ import annotations

import hashlib
import http.client
import os
import re
import sys
import tempfile
import tomllib
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ".devkit/config.toml"
URL = "https://github.com/tlaplus/tlaplus/releases/download/v{version}/tla2tools.jar"
TIMEOUT_SECONDS = 60  # for the connection and for each read
MAX_BYTES = 64 * 1024 * 1024  # the released files are a few MiB


class Pin(NamedTuple):
    path: Path
    version: str
    sha256: str


def file_sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def read_pin(root: Path) -> Pin:
    try:
        table: Any = tomllib.loads((root / CONFIG).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise SystemExit(f"error: cannot read the checker pin from {CONFIG}: {error}") from error
    for key in ("tool", "docs", "models"):
        table = table.get(key) if isinstance(table, dict) else None
    if not isinstance(table, dict):
        raise SystemExit(f"error: {CONFIG} has no [tool.docs.models] table; declare path, version and sha256 there")
    # The version becomes part of the URL, so it holds no separator.
    patterns = {"path": r".+", "version": r"[0-9A-Za-z][0-9A-Za-z.+-]*", "sha256": r"[0-9a-f]{64}"}
    for key, pattern in patterns.items():
        value = table.get(key)
        if not isinstance(value, str) or not re.fullmatch(pattern, value):
            raise SystemExit(f"error: {CONFIG} [tool.docs.models] {key} is missing or malformed: {value!r}")
    path = Path(table["path"])
    if table["path"].startswith("~/"):
        path = path.expanduser()
    return Pin(root / path, table["version"], table["sha256"])


def download(url: str, target: Path, expected: str, urlopen: Callable[..., Any]) -> None:
    """Write ``url`` to ``target`` through a verified temporary file in the same directory."""
    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.")
    scratch = Path(name)
    try:
        size = 0
        with os.fdopen(descriptor, "wb") as handle, urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            while block := response.read(1 << 20):
                size += len(block)
                if size > MAX_BYTES:
                    raise SystemExit(f"error: {url}: larger than {MAX_BYTES} bytes")
                handle.write(block)
        actual = file_sha256(scratch)
        if actual != expected:
            raise SystemExit(f"error: {url}: SHA-256 {actual}, expected {expected}")
        os.replace(scratch, target)
    finally:
        scratch.unlink(missing_ok=True)


def main(root: Path = ROOT, urlopen: Callable[..., Any] = urllib.request.urlopen) -> None:
    pin = read_pin(root)
    url = URL.format(version=pin.version)
    try:
        if pin.path.exists():
            actual = file_sha256(pin.path)
            if actual == pin.sha256:
                print(f"[OK: TLC {pin.version} is present and verified at {pin.path}]")
                return
            print(f"warning: {pin.path}: SHA-256 {actual}, expected {pin.sha256}; fetching it again", file=sys.stderr)
        download(url, pin.path, pin.sha256, urlopen)
    except (OSError, http.client.HTTPException) as error:
        raise SystemExit(f"error: cannot provide {pin.path} from {url}: {error}") from error
    print(f"[FETCHED: TLC {pin.version} sha256={pin.sha256} at {pin.path}]")


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("usage: fetch_tlc.py")
    main()
