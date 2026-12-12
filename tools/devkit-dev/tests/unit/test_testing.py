from __future__ import annotations

import math
import sys
import time

import pytest
from devkit_dev.testing import FakeClock


def test_only_the_selected_clock_advances() -> None:
    real_clock = time.monotonic
    first, second = FakeClock(), FakeClock()
    assert first.monotonic() == second.monotonic() == 0.0

    first.advance(4.5)
    assert first.monotonic() == 4.5
    first.advance(0)
    assert first.monotonic() == 4.5
    assert second.monotonic() == 0.0
    assert time.monotonic is real_clock


@pytest.mark.parametrize("seconds", [-1.0, math.inf, -math.inf, math.nan])
def test_invalid_advance_preserves_the_reading(seconds: float) -> None:
    clock = FakeClock()
    clock.advance(1.5)
    with pytest.raises(ValueError):
        clock.advance(seconds)
    assert clock.monotonic() == 1.5


def test_overflow_preserves_the_reading() -> None:
    clock = FakeClock()
    clock.advance(sys.float_info.max)
    with pytest.raises(ValueError):
        clock.advance(sys.float_info.max)
    assert clock.monotonic() == sys.float_info.max
