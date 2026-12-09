"""Shared test fixtures: a deterministic fake clock."""

from __future__ import annotations

from typing import Iterable

import pytest


class FakeClock:
    """A `Clock` returning scripted values so timings are exact.

    Each call returns the next value from `ticks`. After the last value is
    consumed it keeps returning that last value, so over-reads (e.g. a live
    `elapsed` read) stay deterministic instead of raising.
    """

    def __init__(self, ticks: Iterable[float]) -> None:
        self._ticks = list(ticks)
        self._index = 0

    def __call__(self) -> float:
        if self._index < len(self._ticks):
            value = self._ticks[self._index]
            self._index += 1
        else:
            value = self._ticks[-1]
        return value


@pytest.fixture
def fake_clock() -> type[FakeClock]:
    """Return the FakeClock class so tests can script their own ticks."""
    return FakeClock
