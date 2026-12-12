"""Attempt artifact capture against real files and synthetic PNG streams (AC-02, AC-06, AC-07)."""

from __future__ import annotations

import base64
import hashlib
import os
import stat
import struct
import zlib
from pathlib import Path

import pytest
from devkit_dispatch.features.dispatch.repositories.artifacts import Collector, read_image


def _chunk(tag: bytes, body: bytes) -> bytes:
    return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))


def _header(width: int = 1, height: int = 1, depth: int = 8, color: int = 0, interlace: int = 0) -> bytes:
    body = struct.pack(">IIBBBBB", width, height, depth, color, 0, 0, interlace)
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", body)


def _encode(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


_STREAM = zlib.compress(b"\0\xaa")
_PIXELS = _chunk(b"IDAT", _STREAM)
_END = _chunk(b"IEND", b"")
_PNG = _header() + _PIXELS + _END
_LIMIT = 8 * 1024 * 1024


def _reject(result: dict[str, object]) -> None:
    assert set(result) == {"kind", "reason"}
    assert result["reason"] and "secret" not in str(result)


@pytest.mark.parametrize(
    "data",
    [
        _PNG,
        _header(2, 2, interlace=1) + _chunk(b"IDAT", zlib.compress(bytes(7))) + _END,
        _header(depth=1, color=3) + _chunk(b"PLTE", bytes(6)) + _PIXELS + _END,
        _header() + _chunk(b"IDAT", _STREAM[:4]) + _chunk(b"IDAT", _STREAM[4:]) + _END,
    ],
)
def test_capture_and_verify_private_copies(tmp_path: Path, data: bytes) -> None:
    image = tmp_path / "sample"
    image.write_bytes(data)
    captured = read_image(str(image))
    image.unlink()
    assert captured == _encode(data)
    output = tmp_path / "output"
    evidence = tmp_path / "evidence"
    with Collector(output, evidence) as collector:
        for directory in (output, evidence):
            assert stat.S_IMODE(directory.stat().st_mode) == 0o700
        source = output / "test"
        source.write_bytes(data)
        opaque = b"\x00\xff"
        results = [
            (collector.collect({"kind": "image", "data": captured}), "image", data),
            (collector.collect({"kind": "image", "path": str(source)}), "image", data),
            (collector.collect({"kind": "file", "path": source.name}), "file", data),
            (collector.collect({"kind": "file", "data": _encode(opaque)}), "file", opaque),
        ]
        source.write_bytes(b"changed")
    assert len(list(evidence.iterdir())) == len(results)
    for result, kind, content in results:
        copy = Path(str(result["path"]))
        assert result == {
            "kind": kind,
            "sha256": hashlib.sha256(content).hexdigest(),
            "size": len(content),
            "path": str(copy),
        }
        assert copy.parent == evidence and copy.read_bytes() == content
        assert stat.S_IMODE(copy.stat().st_mode) == 0o600


@pytest.mark.parametrize(
    "data",
    [
        b"secret",
        _PNG[:-1],
        _PNG + b"x",
        _header() + _END,
        _header() + _PIXELS[:-1] + bytes([_PIXELS[-1] ^ 1]) + _END,
        _header() + _chunk(b"IDAT", _STREAM[:-1]) + _END,
        _header() + _chunk(b"IDAT", _STREAM * 2) + _END,
        _header() + _chunk(b"IDAT", zlib.compress(b"\x05\xaa")) + _END,
        _header() + _chunk(b"IDAT", zlib.compress(bytes(1024 * 1024))) + _END,
        _header(2**31, 2**31) + _PIXELS + _END,
        _header(height=2) + _PIXELS + _END,
        _header(width=0) + _PIXELS + _END,
        _header(color=3) + _PIXELS + _END,
        _header(depth=3) + _PIXELS + _END,
        _header(interlace=2) + _PIXELS + _END,
        _header() + _chunk(b"ABCD", b"") + _PIXELS + _END,
        _header() + _chunk(b"PLTE", bytes(3)) + _PIXELS + _END,
        _header() + _chunk(b"IDAT", b"") + _chunk(b"tEXt", b"x\0a") + _PIXELS + _END,
    ],
    ids=[
        "signature",
        "truncated",
        "trailing",
        "no-data",
        "crc",
        "zlib-truncated",
        "zlib-trailing",
        "filter",
        "inflate",
        "dimensions",
        "short-rows",
        "empty-row",
        "palette-missing",
        "depth",
        "interlace",
        "critical",
        "palette",
        "noncontiguous",
    ],
)
def test_inputs_and_outputs_reject_invalid_png(tmp_path: Path, data: bytes) -> None:
    output = tmp_path / "out"
    with Collector(output, tmp_path / "copies") as collector:
        source = output / "secret"
        source.write_bytes(data)
        with pytest.raises(ValueError, match="invalid local PNG"):
            read_image(str(source))
        _reject(collector.collect({"kind": "image", "path": "secret"}))
        _reject(collector.collect({"kind": "image", "data": _encode(data)}))
    assert not list((tmp_path / "copies").iterdir())


def test_reject_malformed_reports_without_echoing_payload(tmp_path: Path) -> None:
    with Collector(tmp_path / "out", tmp_path / "copies") as collector:
        for value in ("", "secret?", "é", "Zg", "Zg==\n", "Zh==", "Zm9v=", 12, None, []):
            _reject(collector.collect({"kind": "file", "data": value}))
        _reject(collector.collect({"kind": "secret", "data": "Zg=="}))
        _reject(collector.collect({"kind": "file", "data": "Zg==", "path": "secret"}))
        _reject(collector.collect({"kind": "file"}))


def test_refuse_links_special_files_and_escapes(tmp_path: Path) -> None:
    output = tmp_path / "out"
    secret = tmp_path / "secret"
    secret.write_bytes(_PNG)
    with Collector(output, tmp_path / "copies") as collector:
        (output / "link").symlink_to(secret)
        (output / "hard").hardlink_to(secret)
        (output / "nested").mkdir()
        (output / "nested" / "secret").write_bytes(_PNG)
        (output / "empty").touch()
        os.mkfifo(output / "fifo")
        for name in ("fifo", "hard", "link", "nested", "empty", "missing"):
            with pytest.raises(ValueError):
                read_image(str(output / name))
            _reject(collector.collect({"kind": "file", "path": name}))
        for path in (
            "../secret",
            str(secret),
            f"{output}/../secret",
            "nested/secret",
            "https://host/secret",
            "file:secret",
            "secret\0",
            ".",
            "..",
            "",
        ):
            _reject(collector.collect({"kind": "file", "path": path}))
    assert not list((tmp_path / "copies").iterdir())


@pytest.mark.parametrize("name", ["out", "copies"])
def test_never_reuse_or_follow_replaced_directories(tmp_path: Path, name: str) -> None:
    output = tmp_path / "out"
    evidence = tmp_path / "copies"
    with Collector(output, evidence) as collector:
        (output / "file").write_bytes(b"content")
        directory = tmp_path / name
        directory.rename(tmp_path / "old")
        directory.mkdir(mode=0o700)
        (directory / "file").write_bytes(b"secret")
        _reject(collector.collect({"kind": "file", "path": "file"}))
        assert list(directory.iterdir()) == [directory / "file"]
    fresh_output = tmp_path / "new" if name == "copies" else output
    with pytest.raises(FileExistsError), Collector(fresh_output, evidence):
        pass


def test_replaced_after_open(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    output = tmp_path / "out"
    with Collector(output, tmp_path / "copies") as collector:
        source = output / "file"
        source.write_bytes(b"original")
        replacement = tmp_path / "other"
        replacement.write_bytes(b"swapped!")
        real_open = os.open

        def swap(name: str, flags: int, *, dir_fd: int) -> int:
            fd = real_open(name, flags, dir_fd=dir_fd)
            replacement.replace(source)
            return fd

        monkeypatch.setattr(os, "open", swap)
        _reject(collector.collect({"kind": "file", "path": "file"}))
        assert source.read_bytes() == b"swapped!"


def test_growth_during_capture(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    output = tmp_path / "out"
    with Collector(output, tmp_path / "copies") as collector:
        source = output / "file"
        source.write_bytes(b"original")
        real_fstat = os.fstat

        def grow(fd: int) -> os.stat_result:
            observed = real_fstat(fd)
            if os.path.samestat(observed, source.stat()):
                with source.open("ab") as stream:
                    stream.write(b"extra")
            return observed

        monkeypatch.setattr(os, "fstat", grow)
        result = collector.collect({"kind": "file", "path": "file"})
        assert result == {"kind": "file", "reason": "changed_file"}
        assert source.stat().st_size > len(b"original")
        assert not list((tmp_path / "copies").iterdir())


def test_file_and_aggregate_limits(tmp_path: Path) -> None:
    output = tmp_path / "out"
    with Collector(output, tmp_path / "copies") as collector:
        source = output / "file"
        with source.open("wb") as stream:
            stream.truncate(_LIMIT + 1)
        with pytest.raises(ValueError):
            read_image(str(source))
        _reject(collector.collect({"kind": "file", "path": "file"}))
        _reject(collector.collect({"kind": "file", "data": _encode(bytes(_LIMIT + 1))}))
        with source.open("wb") as stream:
            stream.truncate(_LIMIT)
        for _ in range(4):
            assert collector.collect({"kind": "file", "path": "file"})["size"] == _LIMIT
        _reject(collector.collect({"kind": "file", "data": "Zg=="}))
        _reject(collector.collect({"kind": "file", "path": "file"}))


@pytest.mark.parametrize(
    ("depth", "width", "interlace", "raw", "valid"),
    [
        (8, 1, 0, b"\x00\xff", False),  # Pixel 255 exceeds a two-color palette.
        (8, 2, 0, b"\x01\x01\x01", False),  # Sub reconstructs indices 1 and 2.
        (8, 2, 0, b"\x01\x01\xff", True),  # Sub wraps the second index back to 0.
        (8, 2, 1, b"\x00\x01\x02\x01", True),  # Up resets for each Adam7 pass.
        (8, 2, 1, b"\x00\x01\x02\x02", False),
        (2, 2, 0, b"\x00\x1f", True),  # Last four bits are padding.
        (2, 2, 0, b"\x00\x2f", False),
    ],
)
def test_filtered_palette_indices(
    tmp_path: Path, depth: int, width: int, interlace: int, raw: bytes, valid: bool
) -> None:
    header = _header(width, 1, depth, 3, interlace)
    data = header + _chunk(b"PLTE", bytes(6)) + _chunk(b"IDAT", zlib.compress(raw)) + _END
    path = tmp_path / "indexed.png"
    path.write_bytes(data)
    with Collector(tmp_path / "out", tmp_path / "evidence") as collector:
        result = collector.collect({"kind": "image", "data": _encode(data)})
        if valid:
            assert result["size"] == len(data)
            assert read_image(str(path)) == _encode(data)
        else:
            assert result == {"kind": "image", "reason": "invalid_png"}
            with pytest.raises(ValueError, match="invalid local PNG"):
                read_image(str(path))
