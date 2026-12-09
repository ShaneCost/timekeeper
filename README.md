# timekeeper

Measure elapsed time three ways — a **decorator**, a **context manager**, and a
**generator**. Fully type-annotated, no runtime dependencies, Python 3.10+.

All three read time through a pluggable `Clock` (default `time.perf_counter`)
and produce immutable `Timing` records; `lap` aggregates them into a `LapReport`.

## Setup

From the repo root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .          # add ".[dev]" for pytest, mypy + ruff
```

## Demo

```bash
python demo.py
```

Runs all three surfaces, the injectable `Registry`, the failure cases, and the
empty-iterable case.

## Usage

```python
from timekeeper import timed, timer, lap, timings, clear_timings, Registry
```

### `@timed` — decorator

Times every function call. With no `sink`, timings collect in a registry you read with
`timings()`; pass a `sink` to route them elsewhere. Signature-preserving, and a
call that raises an exception is still recorded (`ok=False`).

```python
@timed() # label defaults to the function name
def load(path: str) -> bytes: ...

@timed(label="fetch", sink=lambda t: print(f"{t.label}: {t.elapsed:.3f}s"))
def fetch(url: str) -> bytes: ...

load("data.bin")
for t in timings():
    print(t)
clear_timings()
```

### `timer` — context manager

Times a block of code. The handle reads *live* while the block runs and *final* after.
A block that raises an exception still records (`ok=False`), then re-raises.

```python
with timer(label="db-load") as t:
    rows = load()
    print(t.elapsed)        # live
print(t.elapsed)            # final
print(t.timing)             # completed Timing record
```

### `lap` — generator

Wraps an iterable, yielding items unchanged while timing each iteration. Read `.report`
after iterating; an empty iterable is handled gracefully.

```python
laps = lap(dataset, label="process")
for item in laps:
    process(item)
print(laps.report)          # per-item, total, mean, slowest
```

### `Registry` — collect timings yourself

A `Registry` is a `Sink` (it's callable), so pass one as `sink=` to route a
decorator's timings into your own isolated collector instead of the shared
default registry. Read them back with `snapshot()` (an immutable tuple) and
reset with `clear()`.

```python
audit = Registry()

@timed(label="task", sink=audit)
def task() -> None: ...

task()
print(audit.snapshot())     # the timings collected in *this* registry
print(timings())            # default registry — untouched, still empty
audit.clear()
```

## Public API

| Name | Purpose |
| --- | --- |
| `timed`, `timer`, `lap` | the three timing surfaces |
| `Timing`, `LapReport` | immutable result records |
| `Clock`, `DEFAULT_CLOCK` | the clock protocol and its default |
| `Stopwatch`, `LapTimer` | handles returned by `timer` / `lap` |
| `Registry` | an injectable sink for isolated timing collection |
| `timings`, `clear_timings` | read / reset the default-sink registry |

## Development

Install the dev extras (`pip install -e ".[dev]"`), then from the repo root:

```bash
pytest          # run the suite with coverage (fails under 90%)
mypy            # strict type-check of src/
```

### Project layout

The package is organized in strict one-way layers behind a thin facade
(`surfaces` → `engine` → `domain`), so importers never need to know the layout:

```
src/timekeeper/
  __init__.py        facade — re-exports the public API
  domain/            pure data + contracts: Clock, Timing, LapReport
  engine/            the shared Measurement primitive and the Registry sink
  surfaces/          timed / timer / lap — thin adapters over the engine
```

`domain` depends on nothing internal; `engine` depends only on `domain`; the
`surfaces` depend on both. The single `Measurement` primitive in `engine` owns
all start/end/`ok` logic, so each surface is a thin adapter rather than a
re-implementation.

### Testing & types

The injectable `Clock` is the seam that makes the suite deterministic: tests
feed a fake clock with scripted values and assert exact `elapsed` figures, with
no real sleeping. Coverage sits at ~99% (gated at 90% via `--cov-fail-under`),
and `mypy` runs in strict mode over `src/`. `py.typed` ships the type
information to downstream users.
