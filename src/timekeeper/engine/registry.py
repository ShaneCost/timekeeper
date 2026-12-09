"""Timing sinks and the injectable registry.

A `Sink` is anywhere a completed `Timing` can be routed. A `Registry` is a
`Sink` that accumulates timings in memory; because it is callable, it drops
straight into any API expecting a `Sink`. The package owns one default
`Registry` instance, which the decorator uses when given no explicit sink
and which the module-level `timings()` / `clear_timings()` helpers delegate to.
"""

from __future__ import annotations

from typing import Callable

from ..domain.models import Timing

__all__ = ["Sink", "Registry", "default_registry"]

Sink = Callable[[Timing], None]


class Registry:
    """An in-memory `Sink` that collects timings, oldest first.

    A `Registry` instance is itself a valid `Sink`: calling it records a
    `Timing`. Create your own for isolated collection, or use the package
    default via `timings()` / `clear_timings()`.
    """

    __slots__ = ("_timings",)

    def __init__(self) -> None:
        self._timings: list[Timing] = []

    def __call__(self, timing: Timing) -> None:
        """Record a timing (makes the registry usable as a `Sink`)."""
        self._timings.append(timing)

    def record(self, timing: Timing) -> None:
        """Record a timing (explicit alias for `__call__`)."""
        self._timings.append(timing)

    def snapshot(self) -> tuple[Timing, ...]:
        """Every recorded timing, oldest first, as an immutable tuple."""
        return tuple(self._timings)

    def clear(self) -> None:
        """Discard every recorded timing."""
        self._timings.clear()

    def __len__(self) -> int:
        return len(self._timings)


# The package-wide default registry, used by the decorator's default sink.
default_registry = Registry()
