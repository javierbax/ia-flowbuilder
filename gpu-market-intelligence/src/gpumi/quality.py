"""Data quality checks run on every cycle's offers. Results are stored in the dq dataset."""
from __future__ import annotations

from collections import Counter

# Field names seen on every offer in Phase 1 (2026-12-18). New or missing names = schema drift.
KNOWN_FIELDS = frozenset("""
ask_contract_id avail_vol_ask_id avail_vol_dph avail_vol_size bundle_id bundled_results bw_nvlink cluster_id
compute_cap cpu_arch cpu_cores cpu_cores_effective cpu_ghz cpu_name cpu_ram credit_discount_max cuda_max_good
direct_port_count discount_rate discounted_dph_total discounted_hourly disk_bw disk_name disk_space dlperf
dlperf_per_dphtotal dph_base dph_total dph_total_adj driver_vers driver_version duration end_date
expected_reliability external flops_per_dphtotal geolocation geolocode gpu_arch gpu_display_active gpu_frac
gpu_ids gpu_lanes gpu_max_power gpu_max_temp gpu_mem_bw gpu_name gpu_ram gpu_total_ram has_avx host_id
hosting_type hostname id inet_down inet_down_cost inet_up inet_up_cost instance internet_down_cost_per_tb
internet_up_cost_per_tb is_bid is_vm_deverified logo machine_id min_bid mobo_name num_gpus nw_disk_avg_bw
nw_disk_max_bw nw_disk_min_bw os_version pci_gen pcie_bw public_ipaddr reliability reliability2 reliability_mult
rentable rented resource_type rn score search sla_broker_rate sla_r_claim sla_sigma_x start_date static_ip
storage_cost storage_total_cost target_reliability time_remaining time_remaining_isbid total_flops vericode
verification vms_enabled vram_costperhour webpage
""".split())
REQUIRED = ("id", "machine_id", "gpu_name", "num_gpus", "dph_total", "rentable", "gpu_frac")


def check_raw(offers: list[dict]) -> list[dict]:
    out = []
    missing = Counter(f for o in offers for f in REQUIRED if o.get(f) is None)
    for f, n in missing.items():
        out.append(_r("required_field_null", "error", n, f))
    new = Counter(k for o in offers for k in o if k not in KNOWN_FIELDS)
    for k, n in new.items():
        out.append(_r("schema_new_field", "warning", n, k))
    if offers:
        gone = Counter(k for o in offers for k in KNOWN_FIELDS if k not in o)
        for k, n in gone.items():
            if n == len(offers):
                out.append(_r("schema_missing_field", "warning", n, k))
    return out


def check_rows(rows: list[dict]) -> list[dict]:
    out = []
    def bad(name, pred, detail="", severity="error"):
        n = sum(1 for r in rows if pred(r))
        if n:
            out.append(_r(name, severity, n, detail))
    bad("price_out_of_range", lambda r: r["dph_total"] is not None and not (0 < r["dph_total"] < 1000), "0<dph_total<1000")
    bad("num_gpus_out_of_range", lambda r: r["num_gpus"] is not None and not (1 <= r["num_gpus"] <= 64))
    bad("gpu_frac_out_of_range", lambda r: r["gpu_frac"] is not None and not (0 < r["gpu_frac"] <= 1))
    bad("reliability_out_of_range", lambda r: r["reliability"] is not None and not (0 <= r["reliability"] <= 1))
    bad("gpu_ids_count_mismatch", lambda r: r["gpu_ids"] and r["num_gpus"] and len(r["gpu_ids"]) != r["num_gpus"])
    bad("unknown_country", lambda r: r["country_code"] is None, severity="warning")
    dup = sum(n - 1 for n in Counter((r["sweep_id"], r["offer_id"]) for r in rows).values() if n > 1)
    if dup:
        out.append(_r("duplicate_offer_in_sweep", "info", dup, "deduplicated on write"))
    return out


def _r(check: str, severity: str, count: int, detail: str = "") -> dict:
    return {"check": check, "severity": severity, "count": int(count), "detail": detail}
