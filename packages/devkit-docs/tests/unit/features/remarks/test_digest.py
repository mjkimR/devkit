"""Anchor digests: CRLF and LF UTF-8 text hash alike, other bytes hash raw (``SPEC-volatile-remarks-store`` AC-04)."""

from __future__ import annotations

import hashlib

import pytest

from devkit_docs.features.remarks.services.digest import content_digest

CONTRACT = "CAP-DOCS-volatile-remarks"


@pytest.mark.contract(f"{CONTRACT}#anchor-digests")
def test_crlf_and_lf_text_share_the_lf_digest() -> None:
    lf = "première\nligne\n".encode()
    crlf = "première\r\nligne\r\n".encode()
    expected = f"sha256:{hashlib.sha256(lf).hexdigest()}"
    assert content_digest(lf) == content_digest(crlf) == expected


@pytest.mark.contract(f"{CONTRACT}#anchor-digests")
def test_non_utf8_bytes_hash_raw() -> None:
    data = b"\xff\xfe\r\n\x00binary"
    assert content_digest(data) == f"sha256:{hashlib.sha256(data).hexdigest()}"


def test_a_lone_carriage_return_is_content() -> None:
    assert content_digest(b"a\rb") != content_digest(b"a\nb")
