"""Domain layer: pure data and contracts, with no internal dependencies.

Holds the `Clock` protocol / `DEFAULT_CLOCK` seam and the immutable result
records (`Timing`, `LapReport`). Everything else in the package depends on
this layer; this layer depends on nothing above it.
"""

from .clock import DEFAULT_CLOCK, Clock
from .models import LapReport, Timing

__all__ = ["Clock", "DEFAULT_CLOCK", "Timing", "LapReport"]
