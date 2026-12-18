"""One collection cycle under a row budget.

Vocabulary
  slice  - one GPU model name x one rentable state, e.g. "H100 SXM|available".
  band   - a dph_total price range [lo, hi) inside a slice. Bands are learned: a band that
           returns a full page (>= band_limit rows) is split; nearly empty neighbours are merged.
  sweep  - one pass over every band of a slice. A sweep may span several cycles; a slice's
           disappearance analysis only compares completed sweeps.
  cycle  - one run (every 15 min) that spends at most the row allowance.

Why bands: Phase 1 showed /bundles/ returns a server-chosen subset when a query matches many
offers. Small queries were close to complete, so every request is kept small.
"""
from __future__ import annotations

import logging
import math
import statistics
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from .client import ApiError, QuotaExceeded, VastClient, next_utc_midnight
from .config import Settings
from .logs import log
from .normalize import normalize_offer, redact
from .quality import check_raw, check_rows
from .state import MAX_PRICE, State, exclusive_lock
from .storage import Storage

logger = logging.getLogger("gpumi.collector")


def slice_key(gpu_name: str, rentable: bool) -> str:
    return f"{gpu_name}|{'available' if rentable else 'unavailable'}"


def parse_slice_key(key: str) -> tuple[str, bool]:
    name, state = key.rsplit("|", 1)
    return name, state == "available"


@dataclass
class SliceSpec:
    key: str
    gpu_name: str
    rentable: bool
    interval: timedelta


def slice_specs(s: Settings) -> list[SliceSpec]:
    specs = []
    for names, hours in ((s.tier_a, s.tier_a_interval_hours), (s.tier_b, s.tier_b_interval_hours)):
        for name in names:
            for rentable in (True, False):
                specs.append(SliceSpec(slice_key(name, rentable), name, rentable, timedelta(hours=hours)))
    return specs


def row_allowance(s: Settings, state: State, now: datetime) -> int:
    """Rows this cycle may spend: an even share of what is left today, capped per cycle."""
    led = state.ledger(now)
    if led.get("locked_until"):
        return 0
    remaining = max(0, s.usable_daily_rows - led["rows"])
    seconds_left = (next_utc_midnight(now) - now).total_seconds()
    cycles_left = max(1, math.ceil(seconds_left / s.interval_seconds))
    return int(min(s.max_rows_per_cycle, remaining // cycles_left if cycles_left > 1 else remaining))


def overdue_score(spec: SliceSpec, st: dict, now: datetime) -> float:
    last = st.get("last_completed")
    if not last:
        return float("inf")
    return (now - datetime.fromisoformat(last)) / spec.interval


def build_query(gpu_name: str, rentable: bool, lo: float, hi: float, limit: int) -> dict:
    return {
        "gpu_name": {"eq": gpu_name}, "rentable": {"eq": rentable},
        "verified": {"eq": "any"}, "external": {"eq": "any"}, "rented": {"eq": "any"},
        "dph_total": {"gte": lo, "lt": hi},
        "order": [["dph_total", "asc"]], "type": "on-demand", "allocated_storage": 5.0,
        "limit": limit,
    }


def split_edge(prices: list[float], lo: float, hi: float) -> float | None:
    """Where to split a full band. None when the band cannot be split (all prices tied)."""
    if hi >= MAX_PRICE and prices:
        cand = statistics.median(prices)
        if lo < cand < hi:
            return cand
        cand = max(prices) * 1.5 + 0.01
        return cand if lo < cand < hi else None
    if prices:
        cand = statistics.median(prices)
        if lo < cand < hi and cand - lo > 1e-6:
            return cand
    if hi - lo > 1e-4:
        return (lo + hi) / 2
    return None


def merge_bands(edges: list[float], band_rows: dict, min_rows: int, cap: int) -> list[float]:
    """Drop an inner edge when both neighbours were nearly empty in the last sweep."""
    out = [edges[0]]
    i = 1
    while i < len(edges) - 1:
        left = band_rows.get(State.band_key(out[-1], edges[i]))
        right = band_rows.get(State.band_key(edges[i], edges[i + 1]))
        if left is not None and right is not None and left < min_rows and right < min_rows and left + right < cap // 2:
            band_rows[State.band_key(out[-1], edges[i + 1])] = left + right
            i += 1
            continue
        out.append(edges[i])
        i += 1
    out.append(edges[-1])
    return out


@dataclass
class CycleResult:
    cycle_id: str
    status: str = "ok"
    message: str = ""
    allowance: int = 0
    rows: int = 0
    calls: int = 0
    offers_written: int = 0
    sweeps_completed: list[str] = field(default_factory=list)


class Collector:
    def __init__(self, settings: Settings, client: VastClient | None = None, clock=None):
        self.s = settings
        self.client = client or VastClient(settings)
        self.storage = Storage(settings.data_dir)
        self.state_path = settings.data_dir / "state" / "collector_state.json"
        self.lock_path = settings.data_dir / "state" / "collector.lock"
        self.clock = clock or (lambda: datetime.now(timezone.utc))

    def run_cycle(self, max_rows: int | None = None) -> CycleResult:
        with exclusive_lock(self.lock_path):
            state = State(self.state_path)
            try:
                return self._run(state, max_rows)
            finally:
                state.save()

    # ------------------------------------------------------------------
    def _run(self, state: State, max_rows: int | None) -> CycleResult:
        started = self.clock()
        cycle_id = started.strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]
        res = CycleResult(cycle_id)
        res.allowance = row_allowance(self.s, state, started)
        if max_rows is not None:
            res.allowance = min(res.allowance, max_rows)
        led = state.ledger(started)
        log(logger, logging.INFO, "cycle_start", cycle_id=cycle_id, allowance=res.allowance,
            rows_used_today=led["rows"], locked_until=led.get("locked_until"))
        if res.allowance <= 0:
            res.status = "skipped"
            res.message = "quota locked" if led.get("locked_until") else "no row budget left today"
            self._write_cycle(res, started, state)
            return res

        offers_rows: dict[tuple, dict] = {}
        band_runs: list[dict] = []
        sweeps_done: list[dict] = []
        dq: list[dict] = []
        raw = self.storage.raw_writer(cycle_id, started)
        specs = {sp.key: sp for sp in slice_specs(self.s)}
        try:
            for key in self._work_order(state, specs, started):
                sp = specs[key]
                if res.allowance - res.rows < self._min_cost():
                    break
                sweep = state.data["sweeps"].get(key)
                if sweep is None:
                    sweep = self._start_sweep(state, sp, self.clock())
                while sweep["pending"]:
                    lo, hi = sweep["pending"][0]
                    est = self._estimate(state, key, lo, hi)
                    if res.allowance - res.rows < est:
                        break
                    done = self._run_band(state, sp, sweep, lo, hi, cycle_id, raw, offers_rows, band_runs, dq, res)
                    if not done:
                        break
                if not sweep["pending"]:
                    sweeps_done.append(self._complete_sweep(state, sp, sweep, self.clock()))
                    res.sweeps_completed.append(sweep["sweep_id"])
                else:
                    break  # budget exhausted mid-sweep; it resumes next cycle
        except QuotaExceeded as e:
            state.lock_until(e.reset_at)
            res.status = "quota_exceeded"
            res.message = f"daily search quota exhausted; locked until {e.reset_at.isoformat()}"
            log(logger, logging.WARNING, "quota_exceeded", cycle_id=cycle_id, reset_at=e.reset_at.isoformat())
        except ApiError as e:
            res.status = "api_error"
            res.message = str(e)[:300]
            log(logger, logging.ERROR, "api_error", cycle_id=cycle_id, error=res.message)
        finally:
            raw.close()

        finished = self.clock()
        rows = list(offers_rows.values())
        dq.extend({"scope": "rows", **c} for c in check_rows(rows))
        for d in dq:
            d.setdefault("cycle_id", cycle_id)
            d.setdefault("ts", finished)
        res.offers_written = len(rows)
        self.storage.write_table("offers", rows, cycle_id, started)
        self.storage.write_table("band_runs", band_runs, cycle_id, started)
        self.storage.write_table("sweeps", sweeps_done, cycle_id, started)
        self.storage.write_table("dq", dq, cycle_id, started)
        self._write_cycle(res, started, state, finished)
        for d in dq:
            if d["severity"] in ("error", "warning"):
                log(logger, logging.WARNING, "dq_issue", cycle_id=cycle_id, check=d["check"], count=d["count"],
                    detail=d["detail"], severity=d["severity"])
        log(logger, logging.INFO, "cycle_end", cycle_id=cycle_id, status=res.status, rows=res.rows,
            calls=res.calls, offers=res.offers_written, sweeps_completed=len(res.sweeps_completed),
            rows_used_today=state.ledger(finished)["rows"])
        return res

    def _min_cost(self) -> int:
        return 4

    def _estimate(self, state: State, key: str, lo: float, hi: float) -> int:
        last = state.slice(key)["band_rows"].get(State.band_key(lo, hi))
        if last is None:
            return min(self.s.band_limit, 12)
        return min(self.s.band_limit, last + 4)

    def _work_order(self, state: State, specs: dict, now: datetime) -> list[str]:
        # 1) sweeps already in progress (oldest first), 2) overdue slices, most overdue first.
        active = sorted((k for k in state.data["sweeps"] if k in specs),
                        key=lambda k: state.data["sweeps"][k]["started"])
        idle = [(overdue_score(sp, state.slice(k), now), k) for k, sp in specs.items() if k not in active]
        due = [k for score, k in sorted(idle, key=lambda x: -x[0]) if score >= 1.0]
        return active + due

    def _start_sweep(self, state: State, sp: SliceSpec, now: datetime) -> dict:
        st = state.slice(sp.key)
        edges = st["bands"]
        sweep = {"sweep_id": f"{now:%Y%m%dT%H%M%SZ}-{uuid.uuid4().hex[:6]}", "started": now.isoformat(),
                 "pending": [[edges[i], edges[i + 1]] for i in range(len(edges) - 1)],
                 "rows": 0, "bands": 0, "saturated": 0, "unsplittable": 0}
        state.data["sweeps"][sp.key] = sweep
        log(logger, logging.INFO, "sweep_start", slice=sp.key, sweep_id=sweep["sweep_id"], bands=len(edges) - 1)
        return sweep

    def _run_band(self, state, sp, sweep, lo, hi, cycle_id, raw, offers_rows, band_runs, dq, res) -> bool:
        q = build_query(sp.gpu_name, sp.rentable, lo, hi, self.s.band_limit)
        try:
            r = self.client.search_offers(q)
        finally:
            res.calls += 1
        now = self.clock()
        n = len(r.offers)
        res.rows += n
        state.add_usage(now, n)
        sweep["rows"] += n
        sweep["bands"] += 1
        raw.write({"ts": now.isoformat(), "cycle_id": cycle_id, "slice_key": sp.key, "sweep_id": sweep["sweep_id"],
                   "request": {"endpoint": "POST /api/v0/bundles/", "body": q}, "status": r.status,
                   "attempts": r.attempts, "elapsed_s": round(r.elapsed_s, 3), "headers": r.headers,
                   "auth_mode": "env_key" if self.s.api_key else "none_or_proxy",
                   "offers": [redact(o, self.s.redact_fields) for o in r.offers]})
        dq.extend({"scope": f"raw:{sp.key}", **c} for c in check_raw(r.offers))
        for o in r.offers:
            row = normalize_offer(o, observed_at=now, cycle_id=cycle_id, slice_key=sp.key,
                                  sweep_id=sweep["sweep_id"], band_lo=lo, band_hi=min(hi, MAX_PRICE))
            offers_rows[(sweep["sweep_id"], row["offer_id"])] = row  # dedupe within sweep
        st = state.slice(sp.key)
        saturated = n >= self.s.band_limit
        action = "ok"
        sweep["pending"].pop(0)
        if saturated:
            sweep["saturated"] += 1
            prices = sorted(o["dph_total"] for o in r.offers if o.get("dph_total") is not None)
            edge = split_edge(prices, lo, hi)
            if edge is None:
                sweep["unsplittable"] += 1
                action = "unsplittable"
                st["band_rows"][State.band_key(lo, hi)] = n
                dq.append({"scope": f"band:{sp.key}", "check": "band_unsplittable", "severity": "warning",
                           "count": n, "detail": f"[{lo},{hi}) full page with tied prices; result may be sampled"})
            else:
                action = f"split@{edge:.6f}"
                st["bands"] = sorted(set(st["bands"]) | {edge})
                sweep["pending"][:0] = [[lo, edge], [edge, hi]]
        else:
            st["band_rows"][State.band_key(lo, hi)] = n
        band_runs.append({"cycle_id": cycle_id, "ts": now, "slice_key": sp.key, "sweep_id": sweep["sweep_id"],
                          "gpu_name": sp.gpu_name, "rentable": sp.rentable, "band_lo": lo,
                          "band_hi": min(hi, MAX_PRICE), "rows": n, "saturated": saturated, "action": action,
                          "attempts": r.attempts, "elapsed_s": r.elapsed_s})
        return True

    def _complete_sweep(self, state: State, sp: SliceSpec, sweep: dict, now: datetime) -> dict:
        st = state.slice(sp.key)
        st["last_completed"] = now.isoformat()
        st["last_rows"] = sweep["rows"]
        # keep only band-row counts for current edges, then merge sparse neighbours
        edges = st["bands"]
        valid = {State.band_key(edges[i], edges[i + 1]) for i in range(len(edges) - 1)}
        st["band_rows"] = {k: v for k, v in st["band_rows"].items() if k in valid}
        st["bands"] = merge_bands(edges, st["band_rows"], self.s.min_band_rows_to_merge, self.s.band_limit)
        del state.data["sweeps"][sp.key]
        log(logger, logging.INFO, "sweep_complete", slice=sp.key, sweep_id=sweep["sweep_id"], rows=sweep["rows"],
            bands=sweep["bands"], saturated=sweep["saturated"])
        return {"sweep_id": sweep["sweep_id"], "slice_key": sp.key, "gpu_name": sp.gpu_name, "rentable": sp.rentable,
                "started_at": datetime.fromisoformat(sweep["started"]), "completed_at": now,
                "rows": sweep["rows"], "bands": sweep["bands"], "saturated_bands": sweep["saturated"],
                "unsplittable_bands": sweep["unsplittable"]}

    def _write_cycle(self, res: CycleResult, started: datetime, state: State, finished: datetime | None = None):
        self.storage.write_table("cycles", [{
            "cycle_id": res.cycle_id, "started_at": started, "finished_at": finished or self.clock(),
            "allowance_rows": res.allowance, "rows": res.rows, "calls": res.calls,
            "offers_written": res.offers_written, "sweeps_completed": len(res.sweeps_completed),
            "status": res.status, "message": res.message,
            "auth_mode": "env_key" if self.s.api_key else "none_or_proxy"}], res.cycle_id, started)
