from __future__ import annotations

import pytest
from devkit_core.core import Deadline, DeadlineExceededError
from devkit_dev.testing import FakeClock


def test_exact_expiry_preserves_step_and_original_budget() -> None:
    clock = FakeClock()

    class ClockDeadline(Deadline):
        def _now(self) -> float:
            return clock.monotonic()

    deadline = ClockDeadline(5)
    custom = ClockDeadline(5, error=lambda step, seconds: TimeoutError(f"{step} took {seconds:g}s"))
    clock.advance(4.5)
    assert deadline.remaining() == 0.5
    deadline.check("read")
    custom.check("read")

    for remaining in (0.0, -0.5):
        clock.advance(0.5)
        assert deadline.remaining() == remaining
        with pytest.raises(DeadlineExceededError) as raised:
            deadline.check("read")
        error = raised.value
        assert (error.code, error.what, error.seconds) == ("DEADLINE_EXCEEDED", "read", 5)
        with pytest.raises(TimeoutError, match=r"^read took 5s$"):
            custom.check("read")
