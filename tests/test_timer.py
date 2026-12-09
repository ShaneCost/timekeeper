"""Tests for the context manager surface: timer / Stopwatch."""

from __future__ import annotations

import pytest

from timekeeper import Stopwatch, timer


def test_timer_returns_stopwatch(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0])
    sw = timer("block", clock=clock)
    assert isinstance(sw, Stopwatch)


def test_live_then_final_elapsed(fake_clock) -> None:
    # enter 0.0; live reads 1.0 and 2.0; exit 3.0
    clock = fake_clock([0.0, 1.0, 2.0, 3.0])
    with timer("block", clock=clock) as t:
        assert t.timing is None
        assert t.elapsed == 1.0
        assert t.elapsed == 2.0
    assert t.timing is not None
    assert t.elapsed == 3.0
    assert t.elapsed == 3.0  # unchanged on re-read


def test_timing_ok_true_on_success(fake_clock) -> None:
    clock = fake_clock([0.0, 2.0])
    with timer("block", clock=clock) as t:
        pass
    assert t.timing is not None
    assert t.timing.ok is True
    assert t.timing.elapsed == 2.0


def test_exception_records_and_reraises(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0])
    with pytest.raises(ValueError):
        with timer("will_fail", clock=clock) as t:
            raise ValueError("boom")
    assert t.timing is not None
    assert t.timing.ok is False
    assert t.timing.elapsed == 1.0
