"""Tests for the public facade: API compatibility and re-exports."""

from __future__ import annotations

import timekeeper


def test_public_api_is_superset_of_original() -> None:
    original = {
        "timed",
        "timer",
        "lap",
        "Timing",
        "LapReport",
        "Clock",
        "DEFAULT_CLOCK",
        "Stopwatch",
        "LapTimer",
        "timings",
        "clear_timings",
    }
    exported = set(timekeeper.__all__)
    assert original <= exported
    # Registry is the one additive name.
    assert "Registry" in exported


def test_all_names_are_importable() -> None:
    for name in timekeeper.__all__:
        assert hasattr(timekeeper, name), name
