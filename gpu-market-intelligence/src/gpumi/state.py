"""Persistent collector state: row ledger, learned price bands, sweeps in progress."""
from __future__ import annotations

import fcntl
import json
import os
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

MAX_PRICE = 1_000_000.0  # open upper bound for the last band ($/h)
DEFAULT_BANDS = [0.0, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0, MAX_PRICE]


def utc_day(ts: datetime) -> str:
    return ts.astimezone(timezone.utc).strftime("%Y-%m-%d")


class State:
    """JSON-backed state. Keys:
    ledger: {"day": "YYYY-MM-DD", "rows": int, "calls": int, "locked_until": iso|None}
    slices: {slice_key: {"bands": [edges], "last_completed": iso|None, "last_rows": int,
                         "band_rows": {"lo:hi": rows}}}
    sweeps: {slice_key: {"sweep_id": str, "started": iso, "pending": [[lo, hi], ...], "rows": int,
                          "saturated": int}}
    """

    def __init__(self, path: Path):
        self.path = Path(path)
        self.data = {"ledger": {"day": None, "rows": 0, "calls": 0, "locked_until": None},
                     "slices": {}, "sweeps": {}}
        if self.path.exists():
            self.data.update(json.loads(self.path.read_text()))

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, prefix=".state.")
        with os.fdopen(fd, "w") as f:
            json.dump(self.data, f, indent=1, sort_keys=True)
        os.replace(tmp, self.path)

    # ---- row ledger -------------------------------------------------------
    def ledger(self, now: datetime) -> dict:
        led = self.data["ledger"]
        if led.get("day") != utc_day(now):
            led.update({"day": utc_day(now), "rows": 0, "calls": 0})
        lu = led.get("locked_until")
        if lu and datetime.fromisoformat(lu) <= now:
            led["locked_until"] = None
        return led

    def add_usage(self, now: datetime, rows: int, calls: int = 1) -> None:
        led = self.ledger(now)
        led["rows"] += rows
        led["calls"] += calls

    def lock_until(self, when: datetime) -> None:
        self.data["ledger"]["locked_until"] = when.isoformat()

    # ---- slices / bands ---------------------------------------------------
    def slice(self, key: str) -> dict:
        return self.data["slices"].setdefault(
            key, {"bands": list(DEFAULT_BANDS), "last_completed": None, "last_rows": None, "band_rows": {}})

    @staticmethod
    def band_key(lo: float, hi: float) -> str:
        return f"{lo:.6f}:{hi:.6f}"


@contextmanager
def exclusive_lock(path: Path):
    """Process lock so two collectors never share one state/quota."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fh = open(path, "w")
    try:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as e:
            raise RuntimeError(f"another collector holds {path}") from e
        yield
    finally:
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()
