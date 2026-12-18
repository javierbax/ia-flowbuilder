"""Phase 1 baseline snapshot of the Vast.ai offer market (read-only).

Calls only POST /api/v0/bundles/ (offer search; rents nothing, costs nothing).
Auth: Authorization: Bearer $VAST_API_KEY when set; otherwise the request is sent
without it (a network proxy may inject the header). The key is never logged.

Strategy (see docs/phase1_api_discovery.md): the endpoint returns a server-chosen
subset when a result set is large, so each (gpu_name, rentable, num_gpus) slice is
recursively split by dph_total price bands until every leaf returns < SPLIT_AT rows.
"""
from __future__ import annotations

import gzip
import json
import os
import sys
import time
from datetime import datetime, timezone

import requests

URL = "https://console.vast.ai/api/v0/bundles/"
SPLIT_AT = int(os.environ.get("SPLIT_AT", "24"))
PAUSE = float(os.environ.get("PAUSE", "1.2"))
REDACT = ("public_ipaddr",)  # host IPs are not needed for market analysis

TARGET_GPUS = [
    "RTX 3090", "RTX 3090 Ti", "RTX 4090", "RTX 4090D", "RTX 5090", "RTX 5090D",
    "RTX PRO 6000 WS", "RTX PRO 6000 S", "RTX PRO 6000 Max-Q",
    "L40S", "L40", "A100 PCIE", "A100 SXM4", "H100 SXM", "H100 PCIE", "H100 NVL",
    "H200", "H200 NVL", "B200", "B300",
]

key = os.environ.get("VAST_API_KEY")
calls = 0


def new_session() -> requests.Session:
    s = requests.Session()
    if key:
        s.headers["Authorization"] = f"Bearer {key}"
    return s


session = new_session()


def post(q: dict) -> list[dict]:
    global calls, session
    delay = 2.0
    for attempt in range(6):
        try:
            r = session.post(URL, json=q, timeout=(10, 20))
        except requests.RequestException as e:
            calls += 1
            print(f"  network error attempt={attempt}: {type(e).__name__}", file=sys.stderr, flush=True)
            session = new_session()
            time.sleep(delay)
            delay *= 2
            continue
        calls += 1
        time.sleep(PAUSE)
        if r.status_code != 200:
            print(f"  HTTP {r.status_code} attempt={attempt} body={r.text[:120]!r}", file=sys.stderr, flush=True)
        if r.status_code == 429:
            if "search_quota_exceeded" in r.text:
                sys.exit("daily search quota exceeded; stopping")
            time.sleep(delay)
            delay *= 2
            continue
        if r.status_code >= 500:
            time.sleep(delay)
            delay *= 2
            continue
        r.raise_for_status()
        return r.json()["offers"]
    raise RuntimeError("gave up after retries")


def sweep(filters: dict, lo: float, hi: float, out: dict, depth: int = 0) -> None:
    q = {"verified": {"eq": "any"}, "external": {"eq": "any"}, "rented": {"eq": "any"},
         "type": "on-demand", "allocated_storage": 5.0,
         "order": [["dph_total", "asc"]], **filters, "dph_total": {"gte": lo, "lt": hi}}
    offers = post(q)
    if os.environ.get("TRACE"):
        print(f"  d={depth} [{lo:.4f},{hi:.4f}) n={len(offers)} {filters.get('num_gpus')}", file=sys.stderr, flush=True)
    for o in offers:
        out[o["id"]] = o
    if len(offers) >= SPLIT_AT and depth < 16 and hi - lo > 1e-4:
        mid = (lo + hi) / 2 if hi < 999 else max(o["dph_total"] for o in offers) * 1.5 + 0.01
        sweep(filters, lo, mid, out, depth + 1)
        sweep(filters, mid, hi, out, depth + 1)


def main(outdir: str) -> None:
    ts = datetime.now(timezone.utc)
    out: dict[int, dict] = {}
    gpus = os.environ["GPUS"].split(",") if os.environ.get("GPUS") else TARGET_GPUS
    for gpu in gpus:
        for rentable in (True, False):
            before = len(out)
            for n in (1, 2, 4, 8):
                sweep({"gpu_name": {"eq": gpu}, "rentable": {"eq": rentable}, "num_gpus": {"eq": n}}, 0.0, 1000.0, out)
            sweep({"gpu_name": {"eq": gpu}, "rentable": {"eq": rentable}, "num_gpus": {"notin": [1, 2, 4, 8]}}, 0.0, 1000.0, out)
            print(f"{gpu:20s} rentable={rentable!s:5s} +{len(out)-before:4d} offers (calls={calls})", flush=True)
    rows = []
    for o in out.values():
        o = {k: v for k, v in o.items() if k not in REDACT}
        rows.append(o)
    fn = os.path.join(outdir, f"offers_{ts:%Y%m%dT%H%M%SZ}.json.gz")
    with gzip.open(fn, "wt") as f:
        json.dump({"collected_at_utc": ts.isoformat(), "endpoint": URL, "split_at": SPLIT_AT,
                   "auth_header_from_env": bool(key), "calls": calls, "offers": rows}, f)
    print(f"wrote {fn}: {len(rows)} offers, {calls} calls, {time.time()-t0:.0f}s")


if __name__ == "__main__":
    t0 = time.time()
    main(sys.argv[1] if len(sys.argv) > 1 else "data/phase1")
