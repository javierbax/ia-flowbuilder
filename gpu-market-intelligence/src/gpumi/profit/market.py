"""Measured market inputs: listing price per GPU-hour and GPU power limits.

Source order: collector Parquet (via DuckDB) if it holds offers in the window, else the
Phase 1 snapshot. One observation per offer id (latest) is used. Stats are computed on
demand for a set of exact API gpu_name values (e.g. ["H100 SXM"]), so an HGX build is
never priced with PCIe/NVL listings of the same family.
"""
from __future__ import annotations

import gzip
import json
import statistics
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..normalize import gpu_family

BASES = ("all_listings", "available_listings", "unavailable_listings")
SIZES = (1, 2, 4, 8)


@dataclass
class PriceStats:
    median: float
    p25: float
    p75: float
    n: int
    basis_note: str = ""


def _q(values: list[float], p: float) -> float:
    v = sorted(values)
    k = (len(v) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def _stats(vals: list[float], note: str) -> PriceStats | None:
    if not vals:
        return None
    return PriceStats(statistics.median(vals), _q(vals, .25), _q(vals, .75), len(vals), note)


@dataclass
class MarketInputs:
    source: str
    window: str
    rows: list[dict]  # family, gpu_name, num_gpus, price_per_gpu_hour, rentable, gpu_max_power, machine_id

    def _select(self, names: list[str], basis: str, size: int | None) -> list[float]:
        out = []
        for r in self.rows:
            if r["gpu_name"] not in names:
                continue
            if basis == "available_listings" and not r["rentable"]:
                continue
            if basis == "unavailable_listings" and r["rentable"]:
                continue
            if size is not None and r["num_gpus"] != size:
                continue
            out.append(r["price_per_gpu_hour"])
        return out

    def price(self, names: list[str], size: int, basis: str, min_n: int = 3) -> PriceStats | None:
        """Median listed $/GPU-hour for offers of `size` GPUs; falls back to all sizes."""
        ps = _stats(self._select(names, basis, size), f"{size}-GPU offers")
        if ps and ps.n >= min_n:
            return ps
        return _stats(self._select(names, basis, None), "all offer sizes (fallback)")

    def power_w(self, names: list[str]) -> tuple[float | None, int]:
        vals = [r["gpu_max_power"] for r in self.rows if r["gpu_name"] in names and r.get("gpu_max_power")]
        return (statistics.median(vals), len(vals)) if vals else (None, 0)

    def machines(self, names: list[str]) -> int:
        return len({r["machine_id"] for r in self.rows if r["gpu_name"] in names})

    def by_size_table(self, names: list[str], basis: str) -> dict:
        return {n: _stats(self._select(names, basis, n), f"{n}-GPU offers") for n in SIZES}


def _clean(rows: list[dict]) -> list[dict]:
    out = []
    for r in rows:
        if not r.get("num_gpus") or r.get("dph_total") is None or r["dph_total"] <= 0:
            continue
        r = dict(r)
        r["price_per_gpu_hour"] = r["dph_total"] / r["num_gpus"]
        r["family"] = r.get("family") or gpu_family(r.get("gpu_name"))
        out.append(r)
    return out


def from_collector(data_dir: Path, days: int = 7) -> MarketInputs | None:
    from ..db import connect
    con = connect(data_dir)
    since = datetime.now(timezone.utc) - timedelta(days=days)
    cols = ["family", "gpu_name", "num_gpus", "dph_total", "rentable", "gpu_max_power", "machine_id", "observed_at"]
    rows = con.execute("""
        SELECT gpu_family, gpu_name, num_gpus, dph_total, rentable, gpu_max_power_w, machine_id, observed_at
        FROM (SELECT *, row_number() OVER (PARTITION BY offer_id ORDER BY observed_at DESC) rn
              FROM offers WHERE observed_at >= ?) WHERE rn = 1
    """, [since]).fetchall()
    if not rows:
        return None
    dicts = _clean([dict(zip(cols, r)) for r in rows])
    t0 = min(d["observed_at"] for d in dicts)
    t1 = max(d["observed_at"] for d in dicts)
    return MarketInputs(f"collector Parquet ({len(dicts)} offers, last {days} days)",
                        f"{t0:%Y-%m-%d %H:%M} – {t1:%Y-%m-%d %H:%M} UTC", dicts)


def from_phase1(path: Path) -> MarketInputs:
    d = json.load(gzip.open(path, "rt"))
    latest: dict[int, dict] = {}
    for o in d["rows"]:
        if o["id"] not in latest or o["observed_at_utc"] > latest[o["id"]]["observed_at_utc"]:
            latest[o["id"]] = o
    rows = _clean([{"gpu_name": o.get("gpu_name"), "num_gpus": o.get("num_gpus"), "dph_total": o.get("dph_total"),
                    "rentable": bool(o.get("rentable")), "gpu_max_power": o.get("gpu_max_power"),
                    "machine_id": o.get("machine_id")} for o in latest.values()])
    ts = sorted(o["observed_at_utc"] for o in latest.values())
    return MarketInputs(f"Phase 1 snapshot {path.name} ({len(rows)} offers)",
                        f"{ts[0][:16].replace('T', ' ')} – {ts[-1][:16].replace('T', ' ')} UTC", rows)


def load(data_dir: Path, phase1_path: Path, days: int = 7) -> MarketInputs:
    """Collector data per GPU name; names the collector has not swept yet come from the Phase 1 snapshot."""
    m = None
    if (Path(data_dir) / "parquet" / "offers").exists():
        m = from_collector(data_dir, days)
    p1 = from_phase1(phase1_path) if Path(phase1_path).exists() else None
    if m is None:
        if p1 is None:
            raise FileNotFoundError("no collector data and no Phase 1 snapshot")
        return p1
    if p1 is None:
        return m
    have = {r["gpu_name"] for r in m.rows}
    extra = [dict(r, source="phase1") for r in p1.rows if r["gpu_name"] not in have]
    if not extra:
        return m
    names = sorted({r["gpu_name"] for r in extra})
    return MarketInputs(f"{m.source}; Phase 1 snapshot for {len(names)} GPU names not yet swept "
                        f"({len(extra)} offers)", f"{m.window}; Phase 1 {p1.window}", m.rows + extra)
