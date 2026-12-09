"""Tests for the generator surface: lap / LapTimer."""

from __future__ import annotations

from timekeeper import LapTimer, lap


def test_lap_returns_laptimer(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0])
    lt = lap([1], label="x", clock=clock)
    assert isinstance(lt, LapTimer)


def test_yields_items_unchanged(fake_clock) -> None:
    # 3 items -> 6 ticks (start/end per item)
    clock = fake_clock([0.0, 1.0, 1.0, 3.0, 3.0, 6.0])
    data = [10, 20, 30]
    out = list(lap(data, label="p", clock=clock))
    assert out == data


def test_report_has_per_item_timings(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0, 1.0, 3.0, 3.0, 6.0])
    laps = lap([10, 20, 30], label="p", clock=clock)
    for _ in laps:
        pass
    report = laps.report
    assert len(report.timings) == 3
    assert report.timings[0].label == "p[0]"
    assert report.timings[0].elapsed == 1.0
    assert report.timings[1].elapsed == 2.0
    assert report.timings[2].elapsed == 3.0
    assert report.total == 6.0
    assert report.slowest is not None
    assert report.slowest.label == "p[2]"


def test_default_label(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0])
    laps = lap([1], clock=clock)
    for _ in laps:
        pass
    assert laps.report.timings[0].label == "lap[0]"


def test_empty_iterable(fake_clock) -> None:
    clock = fake_clock([0.0])
    laps = lap([], label="nothing", clock=clock)
    for _ in laps:  # body never runs
        pass
    report = laps.report
    assert report.timings == ()
    assert str(report) == "LapReport: no items timed"


def test_report_before_iteration_is_empty(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0])
    laps = lap([1], clock=clock)
    assert laps.report.timings == ()


def test_reiteration_resets_timings(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0, 5.0, 7.0])
    laps = lap([1], clock=clock)
    for _ in laps:
        pass
    assert len(laps.report.timings) == 1
    for _ in laps:
        pass
    assert len(laps.report.timings) == 1  # reset, not appended
