"""Shared test utilities for workspace packages."""

from __future__ import annotations

import math


class FakeClock:
    """A monotonic clock that starts at zero and advances only on request."""

    def __init__(self) -> None:
        self._seconds = 0.0

    def monotonic(self) -> float:
        return self._seconds

    def advance(self, seconds: float) -> None:
        """Advance by a nonnegative interval, keeping the reading finite."""
        reading = self._seconds + seconds
        if seconds < 0 or not math.isfinite(reading):
            raise ValueError("Clock advances must be nonnegative and keep the reading finite")
        self._seconds = reading
