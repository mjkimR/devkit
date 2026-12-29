"""The batch schema refuses malformed data before invoking a reader."""

from __future__ import annotations

import click
import pytest
from devkit_core.base.errors import ArgumentError

from devkit_docs.features.documents.cli.batch import requests


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "[]",
        "{}",
        "[false]",
        "[null]",
        '[{"seed": null}]',
        '[{"seed":"x","seed":"y"}]',
        '[{"seed":"x","offset":true}]',
        '[{"seed":"x","limit":1.0}]',
        '[{"seed":"x","depth":NaN}]',
        '[{"seed":"x","offset":Infinity}]',
        '[{"seed":"x","paths":[]}]',
        '[{"seed":"x","paths":[3]}]',
        '[{"seed":"x"},{"matrix":false}]',
        '[{"seed":"x","other":1}]',
    ],
)
def test_invalid_shape(raw: str) -> None:
    with click.Context(click.Command("paths")), pytest.raises(ArgumentError) as failure:
        requests((raw,), {"seed": str, "paths": list}, dict, required="seed")
    assert failure.value.code == "ARGUMENT_INVALID"
    assert failure.value.target_files == ("--batch",)


def test_each_request_keeps_its_input_order() -> None:
    raw = '[{"paths":["x","y","x"]},{"text":true},{"text":false}]'
    with click.Context(click.Command("choices")):
        assert requests((raw,), {"paths": list, "text": bool}, dict) == [
            {"paths": ("x", "y", "x")},
            {"text": True},
            {"text": False},
        ]
