"""Offer JSON -> flat, typed record for Parquet.

Availability states (stored in `availability_state`):
  available   - offer returned with rentable=true (could be rented at observation time)
  unavailable - offer returned with rentable=false (rented, reserved or blocked: the API
                does not say which; never treated as a confirmed rental)
The third state, unknown (an offer or machine that was not observed again), is
derived later from completed sweeps (see db.py). It is never inferred here.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone

from .config import GPU_FAMILIES

_FAMILY_RE = [(name, re.compile(p)) for name, p in GPU_FAMILIES.items()]


def gpu_family(gpu_name: str | None) -> str | None:
    if not gpu_name:
        return None
    for name, rx in _FAMILY_RE:
        if rx.search(gpu_name):
            return name
    return None


def parse_geolocation(geo: str | None) -> tuple[str | None, str | None]:
    """'Texas, US' -> ('Texas', 'US'); 'US' -> (None, 'US')."""
    if not geo:
        return None, None
    parts = [p.strip() for p in geo.split(",")]
    cc = parts[-1] if parts and re.fullmatch(r"[A-Z]{2}", parts[-1] or "") else None
    region = ", ".join(parts[:-1]) if cc and len(parts) > 1 else (None if cc else geo.strip())
    return (region or None), cc


def _f(x):
    try:
        return None if x is None else float(x)
    except (TypeError, ValueError):
        return None


def _i(x):
    try:
        return None if x is None else int(x)
    except (TypeError, ValueError):
        return None


def _ts(x):
    v = _f(x)
    if v is None or v <= 0:
        return None
    try:
        return datetime.fromtimestamp(v, timezone.utc)
    except (OverflowError, OSError, ValueError):
        return None


# (column, arrow type name) - the normalized schema contract.
SCHEMA = [
    ("observed_at", "timestamp"), ("cycle_id", "string"), ("slice_key", "string"), ("sweep_id", "string"),
    ("band_lo", "float64"), ("band_hi", "float64"),
    ("offer_id", "int64"), ("ask_contract_id", "int64"), ("bundle_id", "int64"),
    ("machine_id", "int64"), ("host_id", "int64"),
    ("gpu_name", "string"), ("gpu_family", "string"), ("gpu_arch", "string"), ("compute_cap", "int64"),
    ("num_gpus", "int64"), ("gpu_frac", "float64"), ("machine_total_gpus", "int64"),
    ("gpu_ids", "list<int64>"), ("gpu_ram_mb", "float64"), ("gpu_total_ram_mb", "float64"),
    ("gpu_mem_bw", "float64"), ("gpu_max_power_w", "float64"),
    ("dph_total", "float64"), ("dph_base", "float64"), ("price_per_gpu_hour", "float64"),
    ("min_bid", "float64"), ("storage_cost_gb_month", "float64"),
    ("inet_up_cost_gb", "float64"), ("inet_down_cost_gb", "float64"),
    ("rentable", "bool"), ("availability_state", "string"),
    ("verification", "string"), ("reliability", "float64"), ("reliability2", "float64"),
    ("hosting_type", "int64"), ("geolocation", "string"), ("region", "string"), ("country_code", "string"),
    ("pci_gen", "float64"), ("pcie_bw_gbs", "float64"), ("gpu_lanes", "int64"),
    ("inet_up_mbps", "float64"), ("inet_down_mbps", "float64"), ("static_ip", "bool"),
    ("direct_port_count", "int64"),
    ("cpu_name", "string"), ("cpu_cores_effective", "float64"), ("cpu_ram_mb", "float64"),
    ("disk_space_gb", "float64"), ("disk_bw_mbs", "float64"),
    ("dlperf", "float64"), ("total_flops", "float64"), ("driver_version", "string"), ("cuda_max_good", "float64"),
    ("start_date", "timestamp"), ("end_date", "timestamp"), ("duration_days", "float64"),
    ("is_bid", "bool"), ("vms_enabled", "bool"),
]
COLUMNS = [c for c, _ in SCHEMA]


def normalize_offer(o: dict, *, observed_at: datetime, cycle_id: str, slice_key: str, sweep_id: str,
                    band_lo: float, band_hi: float) -> dict:
    num = _i(o.get("num_gpus"))
    frac = _f(o.get("gpu_frac"))
    dph = _f(o.get("dph_total"))
    region, cc = parse_geolocation(o.get("geolocation"))
    rentable = o.get("rentable")
    rentable = bool(rentable) if rentable is not None else None
    dur = _f(o.get("duration"))
    return {
        "observed_at": observed_at, "cycle_id": cycle_id, "slice_key": slice_key, "sweep_id": sweep_id,
        "band_lo": band_lo, "band_hi": band_hi,
        "offer_id": _i(o.get("id")), "ask_contract_id": _i(o.get("ask_contract_id")), "bundle_id": _i(o.get("bundle_id")),
        "machine_id": _i(o.get("machine_id")), "host_id": _i(o.get("host_id")),
        "gpu_name": o.get("gpu_name"), "gpu_family": gpu_family(o.get("gpu_name")), "gpu_arch": o.get("gpu_arch"),
        "compute_cap": _i(o.get("compute_cap")),
        "num_gpus": num, "gpu_frac": frac,
        "machine_total_gpus": round(num / frac) if num and frac else None,
        "gpu_ids": [int(g) for g in (o.get("gpu_ids") or [])],
        "gpu_ram_mb": _f(o.get("gpu_ram")), "gpu_total_ram_mb": _f(o.get("gpu_total_ram")),
        "gpu_mem_bw": _f(o.get("gpu_mem_bw")), "gpu_max_power_w": _f(o.get("gpu_max_power")),
        "dph_total": dph, "dph_base": _f(o.get("dph_base")),
        "price_per_gpu_hour": dph / num if dph is not None and num else None,
        "min_bid": _f(o.get("min_bid")), "storage_cost_gb_month": _f(o.get("storage_cost")),
        "inet_up_cost_gb": _f(o.get("inet_up_cost")), "inet_down_cost_gb": _f(o.get("inet_down_cost")),
        "rentable": rentable,
        "availability_state": None if rentable is None else ("available" if rentable else "unavailable"),
        "verification": o.get("verification"), "reliability": _f(o.get("reliability")),
        "reliability2": _f(o.get("reliability2")), "hosting_type": _i(o.get("hosting_type")),
        "geolocation": o.get("geolocation"), "region": region, "country_code": cc,
        "pci_gen": _f(o.get("pci_gen")), "pcie_bw_gbs": _f(o.get("pcie_bw")), "gpu_lanes": _i(o.get("gpu_lanes")),
        "inet_up_mbps": _f(o.get("inet_up")), "inet_down_mbps": _f(o.get("inet_down")),
        "static_ip": o.get("static_ip"), "direct_port_count": _i(o.get("direct_port_count")),
        "cpu_name": o.get("cpu_name"), "cpu_cores_effective": _f(o.get("cpu_cores_effective")),
        "cpu_ram_mb": _f(o.get("cpu_ram")), "disk_space_gb": _f(o.get("disk_space")), "disk_bw_mbs": _f(o.get("disk_bw")),
        "dlperf": _f(o.get("dlperf")), "total_flops": _f(o.get("total_flops")),
        "driver_version": o.get("driver_version"), "cuda_max_good": _f(o.get("cuda_max_good")),
        "start_date": _ts(o.get("start_date")), "end_date": _ts(o.get("end_date")),
        "duration_days": dur / 86400 if dur is not None else None,
        "is_bid": o.get("is_bid"), "vms_enabled": o.get("vms_enabled"),
    }


def redact(o: dict, fields: tuple[str, ...]) -> dict:
    return {k: v for k, v in o.items() if k not in fields}
