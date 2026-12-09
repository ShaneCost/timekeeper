"""Surfaces layer: the three public timing surfaces.

Each surface is a thin adapter over the engine's `Measurement` primitive:
`timed` (decorator), `timer` / `Stopwatch` (context manager), and
`lap` / `LapTimer` (generator). Depends on the engine and domain layers.
"""

from .lap import LapTimer, lap
from .timed import clear_timings, timed, timings
from .timer import Stopwatch, timer

__all__ = [
    "timed",
    "timings",
    "clear_timings",
    "timer",
    "Stopwatch",
    "lap",
    "LapTimer",
]
