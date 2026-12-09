"""Tests for the domain layer: Timing and LapReport."""

from __future__ import annotations

from timekeeper import DEFAULT_CLOCK, LapReport, Timing


def test_default_clock_is_callable_returning_float() -> None:
    value = DEFAULT_CLOCK()
    assert isinstance(value, float)


def test_timing_elapsed() -> None:
    t = Timing(label="x", start=1.0, end=3.5)
    assert t.elapsed == 2.5
    assert t.ok is True


def test_timing_str_ok() -> None:
    t = Timing(label="load", start=0.0, end=1.0)
    assert str(t) == "load: 1.000000s"


def test_timing_str_failed() -> None:
    t = Timing(label="load", start=0.0, end=1.0, ok=False)
    assert str(t) == "load: 1.000000s (failed)"


def test_timing_is_frozen() -> None:
    t = Timing(label="x", start=0.0, end=1.0)
    try:
        t.label = "y"  # type: ignore[misc]
    except AttributeError:
        pass
    else:  # pragma: no cover
        raise AssertionError("Timing should be immutable")


def test_lapreport_empty() -> None:
    r = LapReport()
    assert r.timings == ()
    assert r.total == 0.0
    assert r.mean == 0.0
    assert r.slowest is None
    assert str(r) == "LapReport: no items timed"


def test_lapreport_aggregates() -> None:
    timings = (
        Timing(label="a[0]", start=0.0, end=1.0),
        Timing(label="a[1]", start=1.0, end=4.0),
        Timing(label="a[2]", start=4.0, end=5.0),
    )
    r = LapReport(timings)
    assert r.total == 5.0
    assert r.mean == 5.0 / 3
    slowest = r.slowest
    assert slowest is not None
    assert slowest.label == "a[1]"
    assert slowest.elapsed == 3.0


def test_lapreport_str_lists_items_and_summary() -> None:
    r = LapReport(
        (
            Timing(label="p[0]", start=0.0, end=1.0),
            Timing(label="p[1]", start=1.0, end=3.0),
        )
    )
    text = str(r)
    assert "LapReport: 2 items" in text
    assert "p[0]: 1.000000s" in text
    assert "total:   3.000000s" in text
    assert "mean:    1.500000s" in text
    assert "slowest: p[1] (2.000000s)" in text
