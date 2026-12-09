"""Context manager surface: time an arbitrary block of code."""

from __future__ import annotations

from types import TracebackType

from ..domain.clock import DEFAULT_CLOCK, Clock
from ..domain.models import Timing
from ..engine.measure import Measurement

__all__ = ["Stopwatch", "timer"]


class Stopwatch:
    """Handle bound by `timer`: live reading during the block, final after.

    A thin adapter over the engine's `Measurement` primitive.
    """

    def __init__(self, label: str, clock: Clock = DEFAULT_CLOCK) -> None:
        self._measurement = Measurement(label, clock)

    def __enter__(self) -> Stopwatch:
        self._measurement.__enter__()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self._measurement.__exit__(exc_type, exc, tb)

    @property
    def elapsed(self) -> float:
        """Seconds so far (while running) or the final duration (after exit)."""
        return self._measurement.elapsed

    @property
    def timing(self) -> Timing | None:
        """The completed `Timing`, or None until the block exits."""
        return self._measurement.timing


def timer(label: str, *, clock: Clock = DEFAULT_CLOCK) -> Stopwatch:
    """Time a block: `with timer("label") as t: ...` then read `t.elapsed`."""
    return Stopwatch(label, clock)
