"""Decorator surface: time every call to a function."""

from __future__ import annotations

from functools import wraps
from typing import Callable, ParamSpec, TypeVar

from ..domain.clock import DEFAULT_CLOCK, Clock
from ..domain.models import Timing
from ..engine.measure import Measurement
from ..engine.registry import Sink, default_registry

__all__ = ["timed", "timings", "clear_timings"]

P = ParamSpec("P")
R = TypeVar("R")


def timings() -> tuple[Timing, ...]:
    """Every Timing recorded via the default sink, oldest first."""
    return default_registry.snapshot()


def clear_timings() -> None:
    """Empty the default registry."""
    default_registry.clear()


def timed(
    label: str | None = None,
    *,
    sink: Sink | None = None,
    clock: Clock = DEFAULT_CLOCK,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Decorate a function so each call records a `Timing`.

    With no `sink`, timings collect in the default registry (read via
    `timings()`). `label` defaults to the function's qualified name.
    """
    record: Sink = sink if sink is not None else default_registry

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        name = label if label is not None else func.__qualname__

        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            m = Measurement(name, clock)
            try:
                with m:
                    return func(*args, **kwargs)
            finally:
                # Record on both success and failure (ok=False); a raising
                # call still propagates after its timing is sent to the sink.
                timing = m.timing
                if timing is not None:
                    record(timing)

        return wrapper

    return decorator
