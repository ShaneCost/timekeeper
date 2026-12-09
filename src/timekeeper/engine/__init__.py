"""Engine layer: the measurement primitive and timing sinks.

Depends only on the domain layer. The surfaces depend on this layer. The
`Measurement` primitive is deliberately internal; `Registry` / `Sink` are
part of the package's public surface (re-exported from the top level).
"""

from .measure import Measurement
from .registry import Registry, Sink, default_registry

__all__ = ["Measurement", "Registry", "Sink", "default_registry"]
