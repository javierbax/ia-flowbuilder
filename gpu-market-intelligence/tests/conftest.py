"""Fake Vast.ai /bundles/ endpoint for offline tests."""
from __future__ import annotations

import itertools
import json
from datetime import datetime, timedelta, timezone

import pytest
import requests

from gpumi.client import VastClient
from gpumi.config import Settings


def make_offer(oid, machine_id, gpu_name="H100 SXM", num_gpus=1, total=8, price_per_gpu=2.0,
               rentable=True, geo="Texas, US", gpu_ids=None, **extra):
    o = {
        "id": oid, "ask_contract_id": oid, "bundle_id": oid + 1000, "machine_id": machine_id, "host_id": machine_id // 10,
        "gpu_name": gpu_name, "num_gpus": num_gpus, "gpu_frac": num_gpus / total,
        "gpu_ids": gpu_ids if gpu_ids is not None else [machine_id * 100 + i for i in range(num_gpus)],
        "dph_total": price_per_gpu * num_gpus, "dph_base": price_per_gpu * num_gpus * 0.99,
        "rentable": rentable, "rented": False, "geolocation": geo, "reliability": 0.99, "reliability2": 0.99,
        "verification": "verified", "pci_gen": 5.0, "pcie_bw": 50.0, "gpu_lanes": 16,
        "inet_up": 1000.0, "inet_down": 2000.0, "gpu_ram": 81559, "gpu_total_ram": 81559 * num_gpus,
        "public_ipaddr": "203.0.113.7", "start_date": 1797612334.0, "end_date": 1798181244.0,
        "duration": 568910.0, "min_bid": 1.5, "storage_cost": 0.2,
    }
    o.update(extra)
    return o


class FakeResponse:
    def __init__(self, status, body, headers=None):
        self.status_code = status
        self._body = body
        self.text = json.dumps(body) if not isinstance(body, str) else body
        self.headers = requests.structures.CaseInsensitiveDict(headers or {})

    def json(self):
        if isinstance(self._body, str):
            raise ValueError("not json")
        return self._body


class FakeMarket:
    """Applies the query semantics the collector relies on: eq filters, dph_total range,
    ascending price order and `limit` (default cap 64)."""

    def __init__(self, offers):
        self.offers = list(offers)
        self.failures = []       # queue of "500", "network", "quota" injected before normal answers
        self.requests = []
        self.rows_served = 0

    def handle(self, body):
        self.requests.append(body)
        if self.failures:
            f = self.failures.pop(0)
            if f == "500":
                return FakeResponse(500, "boom")
            if f == "network":
                raise requests.ConnectionError("reset")
            if f == "quota":
                return FakeResponse(429, {"error": "search_quota_exceeded", "msg": "Daily search row quota exhausted",
                                          "retry_after": 100, "limit": 20000, "remaining": 0},
                                    {"X-Ratelimit-Reset": str(int(datetime(2030, 1, 2, tzinfo=timezone.utc).timestamp()))})
        out = []
        for o in self.offers:
            ok = True
            for k, cond in body.items():
                if k in ("order", "type", "allocated_storage", "limit"):
                    continue
                if not isinstance(cond, dict):
                    continue
                v = o.get(k)
                for op, x in cond.items():
                    if x == "any":
                        continue
                    if op == "eq" and v != x: ok = False
                    if op == "gte" and not (v is not None and v >= x): ok = False
                    if op == "lt" and not (v is not None and v < x): ok = False
            if ok:
                out.append(o)
        out.sort(key=lambda o: o["dph_total"])
        out = out[: body.get("limit", 64)]
        self.rows_served += len(out)
        return FakeResponse(200, {"offers": out, "truncated": False}, {"x-ratelimit-limit": "30"})


class FakeSession:
    def __init__(self, market):
        self.market = market
        self.headers = {}

    def post(self, url, json=None, timeout=None):
        assert url.endswith("/bundles/")
        return self.market.handle(json)


class Clock:
    def __init__(self, start=datetime(2026, 12, 19, 0, 5, tzinfo=timezone.utc)):
        self.now = start

    def __call__(self):
        self.now += timedelta(seconds=1)
        return self.now

    def advance(self, **kw):
        self.now += timedelta(**kw)


@pytest.fixture
def settings(tmp_path):
    return Settings(api_key="test-secret-key-123", data_dir=tmp_path / "data", request_pause_seconds=0,
                    tier_a=["H100 SXM"], tier_b=["RTX 4090"], band_limit=8, max_rows_per_cycle=500)


def make_client(settings, market):
    return VastClient(settings, session_factory=lambda: FakeSession(market), sleep=lambda s: None)


def market_fixture():
    ids = itertools.count(1)
    offers = []
    for m in range(1, 13):  # 12 H100 machines, 2 offers each, prices 2.0..3.1
        offers.append(make_offer(next(ids), 1000 + m, price_per_gpu=2.0 + m * 0.1))
        offers.append(make_offer(next(ids), 1000 + m, num_gpus=2, price_per_gpu=2.0 + m * 0.1,
                                 gpu_ids=[(1000 + m) * 100 + 4, (1000 + m) * 100 + 5]))
    for m in range(1, 6):  # 5 H100 machines unavailable
        offers.append(make_offer(next(ids), 2000 + m, price_per_gpu=2.5, rentable=False))
    for m in range(1, 31):  # 30 RTX 4090 machines
        offers.append(make_offer(next(ids), 3000 + m, gpu_name="RTX 4090", total=4,
                                 price_per_gpu=0.3 + (m % 10) * 0.02, geo="Mexico, MX"))
    return offers
