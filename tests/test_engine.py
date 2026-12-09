"""Tests for the engine layer: Measurement primitive and Registry."""

from __future__ import annotations

import pytest

from timekeeper import Registry, Timing
from timekeeper.engine.measure import Measurement


def test_measurement_records_timing_on_success(fake_clock) -> None:
    clock = fake_clock([10.0, 12.5])
    with Measurement("block", clock) as m:
        pass
    timing = m.timing
    assert timing is not None
    assert timing.label == "block"
    assert timing.elapsed == 2.5
    assert timing.ok is True


def test_measurement_live_elapsed_while_running(fake_clock) -> None:
    # enter consumes 10.0; first live read 11.0; final exit read 13.0
    clock = fake_clock([10.0, 11.0, 13.0])
    m = Measurement("block", clock)
    with m:
        assert m.timing is None
        assert m.elapsed == 1.0  # live: 11.0 - 10.0
    assert m.timing is not None
    assert m.elapsed == 3.0  # final: frozen from timing


def test_measurement_records_ok_false_on_exception(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0])
    with pytest.raises(ValueError):
        with Measurement("boom", clock) as m:
            raise ValueError("x")
    timing = m.timing
    assert timing is not None
    assert timing.ok is False
    assert timing.elapsed == 1.0


def test_measurement_reentry_resets_timing(fake_clock) -> None:
    clock = fake_clock([0.0, 1.0, 5.0, 9.0])
    m = Measurement("block", clock)
    with m:
        pass
    assert m.timing is not None
    with m:
        assert m.timing is None  # reset on re-enter
    assert m.timing is not None
    assert m.timing.elapsed == 4.0


def test_registry_is_a_sink() -> None:
    reg = Registry()
    t = Timing(label="x", start=0.0, end=1.0)
    reg(t)
    assert reg.snapshot() == (t,)
    assert len(reg) == 1


def test_registry_record_alias() -> None:
    reg = Registry()
    t = Timing(label="x", start=0.0, end=1.0)
    reg.record(t)
    assert reg.snapshot() == (t,)


def test_registry_clear() -> None:
    reg = Registry()
    reg(Timing(label="x", start=0.0, end=1.0))
    reg.clear()
    assert reg.snapshot() == ()
    assert len(reg) == 0


def test_registry_snapshot_is_immutable_copy() -> None:
    reg = Registry()
    reg(Timing(label="x", start=0.0, end=1.0))
    snap = reg.snapshot()
    reg(Timing(label="y", start=1.0, end=2.0))
    assert len(snap) == 1  # snapshot unaffected by later writes
    assert isinstance(snap, tuple)
