"""Consolidate Phase 1 probe responses into one observation dataset + summary.

Input: a directory of saved /bundles/ responses (dict with "offers" or a list of offers).
Each row keeps the offer as returned, minus public_ipaddr, plus observed_at_utc
(file modification time = when the response was saved) and source_file.
"""
import collections, glob, gzip, json, os, re, statistics, sys
from datetime import datetime, timezone

src, out_dir = sys.argv[1], sys.argv[2]
FAMILIES = {
    "RTX 3090": r"^RTX 3090( Ti)?$", "RTX 4090": r"^RTX 4090D?$", "RTX 5090": r"^RTX 5090D?$",
    "RTX PRO 6000": r"^RTX PRO 6000", "L40S": r"^L40S$", "A100": r"^A100 (PCIE|SXM4)$",
    "H100": r"^H100 (SXM|PCIE|NVL)$", "H200": r"^H200( NVL)?$", "B200": r"^B200$",
}
rows = []
for f in sorted(glob.glob(os.path.join(src, "*.json"))):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    offers = d if isinstance(d, list) else d.get("offers", []) if isinstance(d, dict) else []
    ts = datetime.fromtimestamp(os.path.getmtime(f), timezone.utc).isoformat()
    for o in offers:
        if isinstance(o, dict) and "gpu_name" in o:
            o = {k: v for k, v in o.items() if k != "public_ipaddr"}
            o["observed_at_utc"] = ts
            o["source_file"] = os.path.basename(f)
            rows.append(o)
os.makedirs(out_dir, exist_ok=True)
with gzip.open(os.path.join(out_dir, "phase1_observations_20261218.json.gz"), "wt") as fh:
    json.dump({"note": "Phase 1 probe responses from POST /api/v0/bundles/ and PUT /search/asks/, "
               "2026-12-18 17:47-18:12 UTC. Sampled, NOT a complete census (see docs). public_ipaddr removed.",
               "rows": rows}, fh)

def fam(n):
    for k, p in FAMILIES.items():
        if re.search(p, n):
            return k

# machine-level view: one record per machine, state = any rentable offer seen / only non-rentable seen
mach = {}
for o in rows:
    m = mach.setdefault(o["machine_id"], {"gpu_name": o["gpu_name"], "total": None, "rentable": False,
                                          "nonrentable": False, "cc": None, "verification": o.get("verification")})
    if o.get("gpu_frac"):
        m["total"] = round(o["num_gpus"] / o["gpu_frac"])
    m["rentable" if o.get("rentable") else "nonrentable"] = True
    g = (o.get("geolocation") or "")
    m["cc"] = g.split(",")[-1].strip() if "," in g else (g or None)

def pct(v, p):
    v = sorted(v); return v[min(len(v) - 1, int(p * (len(v) - 1) + 0.5))] if v else None

lines = ["# Phase 1 baseline summary (measured, sampled)", "",
         f"Source: {len(rows)} offer observations ({len({o['id'] for o in rows})} distinct offer ids, "
         f"{len(mach)} distinct machines), saved 2026-12-18 17:47–18:12 UTC from live API calls.",
         "", "**Caveats.** The API returns a server-side sample (docs/phase1_api_discovery.md), so counts are",
         "**lower bounds** of what was listed during that window. Probe queries were not designed as a",
         "census, and big families (3090/4090/5090) were sampled more deeply than others.",
         "**Do not read `Unavail. share` as utilization.** Rentable and non-rentable offers were probed at",
         "very different depths per family (e.g. the 4090 got deep rentable-only slicing), so the column",
         "reflects query design, not market state. A balanced design is a Phase 2 job.",
         "`Unavail.` = machines where only non-rentable offers were seen (rented, reserved or blocked: the cause is not exposed).",
         "Prices are listed on-demand `dph_total / num_gpus` ($/GPU-hour, includes 5 GB storage) over distinct",
         "**rentable** offers. They are asking prices, not transaction prices.", "",
         "| Family | Machines seen | GPUs on those machines | Machines w/ rentable offer | Machines only unavail. | Unavail. share of machines | $/GPU-h p10 | median | p90 | n offers |",
         "|---|---|---|---|---|---|---|---|---|---|"]
by_offer = {o["id"]: o for o in rows}
for f in FAMILIES:
    ms = [m for m in mach.values() if fam(m["gpu_name"]) == f]
    pr = [o["dph_total"] / o["num_gpus"] for o in by_offer.values() if fam(o["gpu_name"]) == f and o.get("rentable") and o["num_gpus"]]
    r = sum(m["rentable"] for m in ms); u = sum(1 for m in ms if m["nonrentable"] and not m["rentable"])
    lines.append(f"| {f} | {len(ms)} | {sum(m['total'] or 0 for m in ms)} | {r} | {u} | "
                 f"{(u / len(ms) * 100 if ms else 0):.0f}% | "
                 + " | ".join(f"{x:.3f}" if x is not None else "–" for x in (pct(pr, .1), pct(pr, .5), pct(pr, .9)))
                 + f" | {len(pr)} |")
lines += ["", "## Median $/GPU-hour by offer size (rentable offers)", "",
          "| Family | 1 GPU | 2 GPU | 4 GPU | 8 GPU |", "|---|---|---|---|---|"]
for f in FAMILIES:
    cells = []
    for n in (1, 2, 4, 8):
        pr = [o["dph_total"] / n for o in by_offer.values() if fam(o["gpu_name"]) == f and o.get("rentable") and o["num_gpus"] == n]
        cells.append(f"{statistics.median(pr):.3f} (n={len(pr)})" if pr else "–")
    lines.append(f"| {f} | " + " | ".join(cells) + " |")
lines += ["", "## Top countries by machines seen (target families)", ""]
cc = collections.Counter(m["cc"] for m in mach.values() if fam(m["gpu_name"]))
lines.append(", ".join(f"{k}: {v}" for k, v in cc.most_common(15)))
open(os.path.join(out_dir, "..", "..", "docs", "phase1_baseline_summary.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
