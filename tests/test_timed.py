"""Tests for the decorator surface: timed, timings, clear_timings."""

from __future__ import annotations

import pytest

from timekeeper import Registry, clear_timings, timed, timings


@pytest.fixture(autouse=True)
def _clean_registry():
    """Keep the shared default registry isolated between tests."""
    clear_timings()
    yield
    clear_timings()


def test_default_sink_records_to_registry(fake_clock) -> None:
    clock = fake_clock([0.0, 2.0])

    @timed(label="work", clock=clock)
    def work() -> int:
        return 42

    assert work() == 42
    recorded = timings()
    assert len(recorded) == 1
    assert recorded[0].label == "work"
    assert recorded[0].elapsed == 2.0
    assert recorded[0].ok is True


def test_label_defaults_to_qualname(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0])

    @timed(clock=clock)
    def my_func() -> None:
        return None

    my_func()
    recorded = timings()
    assert recorded[0].label.endswith("my_func")


def test_preserves_signature_metadata(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0])

    @timed(clock=clock)
    def documented(a: int, b: int) -> int:
        """Add two numbers."""
        return a + b

    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Add two numbers."
    assert documented(a=2, b=3) == 5


def test_custom_sink_bypasses_registry(fake_clock) -> None:
    clock = fake_clock([0.0, 3.0])
    sink = Registry()

    @timed(label="routed", sink=sink, clock=clock)
    def work() -> None:
        return None

    work()
    assert len(sink) == 1
    assert sink.snapshot()[0].label == "routed"
    assert timings() == ()  # default registry untouched


def test_exception_still_recorded_with_ok_false(fake_clock) -> None:
    clock = fake_clock([0.0, 1.5])

    @timed(label="boom", clock=clock)
    def work() -> None:
        raise ValueError("x")

    with pytest.raises(ValueError):
        work()
    recorded = timings()
    assert len(recorded) == 1
    assert recorded[0].ok is False
    assert recorded[0].elapsed == 1.5


def test_base_exception_still_recorded(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0])

    @timed(label="interrupted", clock=clock)
    def work() -> None:
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        work()
    recorded = timings()
    assert len(recorded) == 1
    assert recorded[0].ok is False


def test_clear_timings_empties_registry(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0])

    @timed(label="work", clock=clock)
    def work() -> None:
        return None

    work()
    assert len(timings()) == 1
    clear_timings()
    assert timings() == ()
