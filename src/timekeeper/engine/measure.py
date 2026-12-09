"""The single measurement primitive shared by every surface.

Internal to the package: not re-exported from the top-level `timekeeper`
namespace. All three surfaces (`timed`, `timer`, `lap`) are thin adapters
over `Measurement`, so the start/end/ok logic lives in exactly one place.
"""

from __future__ import annotations

from types import TracebackType

from ..domain.clock import DEFAULT_CLOCK, Clock
from ..domain.models import Timing

__all__ = ["Measurement"]


class Measurement:
    """Times a single span and produces one `Timing`.

    Used as a context manager: `start` is captured on enter, `end` on exit,
    and `ok` reflects whether an exception escaped the block. `elapsed` reads
    live while running and is frozen to the final duration after exit.

    `Measurement` never suppresses exceptions; any exception raised inside the
    block propagates unchanged after the `Timing` is recorded.
    """

    __slots__ = ("_label", "_clock", "_start", "_timing")

    def __init__(self, label: str, clock: Clock = DEFAULT_CLOCK) -> None:
        self._label = label
        self._clock = clock
        self._start: float = 0.0
        self._timing: Timing | None = None

    def __enter__(self) -> Measurement:
        self._timing = None
        self._start = self._clock()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        end = self._clock()
        self._timing = Timing(
            label=self._label,
            start=self._start,
            end=end,
            ok=exc_type is None,
        )

    @property
    def elapsed(self) -> float:
        """Seconds so far (while running) or the final duration (after exit)."""
        if self._timing is not None:
            return self._timing.elapsed
        return self._clock() - self._start

    @property
    def timing(self) -> Timing | None:
        """The completed `Timing`, or None until the span finishes."""
        return self._timing
