"""timekeeper: measure elapsed time through three surfaces.

- `timed`   -- decorator, times every call to a function
- `timer`   -- context manager, times an arbitrary block
- `lap`     -- generator, times each item as you iterate

All three read time through a `Clock` (default: `perf_counter`) and
produce `Timing` records; `lap` aggregates them into a `LapReport`.

The package is organized in layers behind this facade: `domain` (pure data
and the clock seam), `engine` (the shared measurement primitive and the
injectable `Registry`), and `surfaces` (the three adapters above). This
module re-exports the public names so importers need not know the layout.
"""

from .domain import DEFAULT_CLOCK, Clock, LapReport, Timing
from .engine import Registry
from .surfaces import (
    LapTimer,
    Stopwatch,
    clear_timings,
    lap,
    timed,
    timer,
    timings,
)

__all__ = [
    # surfaces
    "timed",
    "timer",
    "lap",

    # data model
    "Timing",
    "LapReport",

    # clock seam
    "Clock",
    "DEFAULT_CLOCK",

    # handles (for type annotations / advanced use)
    "Stopwatch",
    "LapTimer",

    # default-sink registry helpers
    "timings",
    "clear_timings",

    # injectable registry (for isolated collection)
    "Registry",
]
