"""Small-pilot analysis: 1-2 PCIe GPUs at an existing site, reverse (max price) payback, sensitivities.

Pilot cost base (vs the node model in model.py):
  - no facility rent, no colocation, no staff ([A] per the request);
  - internet: existing line (0 USD) by default; a dedicated line is a sensitivity;
  - platform sized to Vast verification minimums: system RAM >= 0.95 x total VRAM ([M]-docs rule, [A] RAM price).

Reverse payback: the maximum GPU acquisition price (per card) at which cumulative cash flow, WITHOUT resale,
reaches zero by month N. Pre-tax is the primary measure (tax depends on the owner's other income);
after-tax uses the location's tax rules from assumptions.toml.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

from .model import Build, Scenario, make_scenario, simulate

PILOT_FAMILIES = ["RTX 3090", "RTX 4090", "RTX 5090", "RTX PRO 6000", "L40S", "A100"]


def ram_required_gb(a: dict, family: str, n: int) -> tuple[float, int]:
    """(minimum GB by Vast rule, installed GB rounded up to a standard size)."""
    need = 0.95 * a["pilot"]["vram_gb"][family] * n
    sizes = a["pilot"]["ram_sizes_gb"]
    installed = next((s for s in sizes if s >= need), int(math.ceil(need / 64) * 64))
    return need, installed


def pilot_platform_usd(a: dict, family: str, n: int, ram_usd_per_gb: float | None = None,
                       reuse_platform: bool = False) -> float:
    """Platform cost for a 1-2 GPU host. reuse_platform=True: an existing PC; only RAM top-up is bought."""
    p = a["pilot"]
    per_gb = p["ram_usd_per_gb"] if ram_usd_per_gb is None else ram_usd_per_gb
    _, ram = ram_required_gb(a, family, n)
    if reuse_platform:
        return max(0, ram - 32) * per_gb      # assume the existing PC already has 32 GB
    return p["platform_ex_ram_usd"][f"pcie_{n}"] + ram * per_gb


def pilot_build(a: dict, family: str, n: int, location: str, gpu_unit_usd: float | None = None,
                ram_usd_per_gb: float | None = None, reuse_platform: bool = False) -> Build:
    g = a["gpus"][family]
    if g["build"] != "pcie" or n not in (1, 2):
        raise ValueError("pilots are 1 or 2 PCIe GPUs")
    unit = g["gpu_unit_usd"] if gpu_unit_usd is None else gpu_unit_usd
    plat = pilot_platform_usd(a, family, n, ram_usd_per_gb, reuse_platform)
    imp = a["locations"][location]["import_cost_fraction"]
    return Build(family, n, "pcie", unit * n, plat, (unit * n + plat) * imp)


def pilot_scenario(a: dict, family: str, location: str, n: int, price: float, gpu_power_w: float,
                   dedicated_internet: bool = False, gpu_unit_usd: float | None = None,
                   ram_usd_per_gb: float | None = None, reuse_platform: bool = False, **overrides) -> Scenario:
    p = a["pilot"]
    internet = a["locations"][location]["internet_usd_month"] if dedicated_internet else p["internet_usd_month_existing"]
    b = pilot_build(a, family, n, location, gpu_unit_usd, ram_usd_per_gb, reuse_platform)
    return make_scenario(a, family, location, n, price, gpu_power_w, build=b,
                         internet_usd_month=internet + p["facility_usd_month"], labor_usd_month=0.0, **overrides)


def with_gpu_price(s: Scenario, a: dict, unit: float) -> Scenario:
    """Same scenario with a different per-card price (platform and import share recomputed)."""
    imp = a["locations"][s.location]["import_cost_fraction"]
    b = replace(s.build, gpu_capex=unit * s.n_gpus, import_capex=(unit * s.n_gpus + s.build.platform_capex) * imp)
    return replace(s, build=b)


def cumulative_at(s: Scenario, months: int, after_tax: bool = False) -> float:
    r = simulate(replace(s, horizon_months=months, resale_fraction=0.0), metrics=False)
    return sum(r.cash_flows if after_tax else r.pretax_cash_flows)


def simple_payback_months(s: Scenario, after_tax: bool = False, max_months: int = 120) -> int | None:
    """First month in which cumulative cash flow (no resale) is >= 0."""
    r = simulate(replace(s, horizon_months=max_months, resale_fraction=0.0), metrics=False)
    cum = 0.0
    for i, c in enumerate(r.cash_flows if after_tax else r.pretax_cash_flows):
        cum += c
        if i > 0 and cum >= 0:
            return i
    return None


def max_gpu_price(s: Scenario, a: dict, months: int, after_tax: bool = False, hi: float = 250_000.0) -> float | None:
    """Highest per-card price with cumulative cash flow >= 0 at `months` (no resale). None if even a free GPU
    does not pay back the platform, i.e. the operation loses money before hardware cost."""
    f = lambda u: cumulative_at(with_gpu_price(s, a, u), months, after_tax)
    if f(0.0) < 0:
        return None
    if f(hi) >= 0:
        return hi
    lo = 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if f(mid) >= 0:
            lo = mid
        else:
            hi = mid
    return lo


def required_rental_price(s: Scenario, months: int, after_tax: bool = False, hi: float = 50.0) -> float | None:
    """Lowest listed $/GPU-hour at which cumulative cash flow (no resale) reaches zero by `months`."""
    f = lambda p: cumulative_at(replace(s, price_per_gpu_hour=p), months, after_tax)
    if f(hi) < 0:
        return None
    lo = 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if f(mid) >= 0:
            hi = mid
        else:
            lo = mid
    return hi


@dataclass
class PilotRow:
    family: str
    n: int
    location: str
    price: float
    price_n: int
    price_note: str
    capex: float
    platform: float
    ram_gb: int
    host_rev_month: float
    elec_month: float
    ebitda_month: float
    payback_pretax: int | None
    payback_aftertax: int | None
    max_price: dict          # months -> (pretax, aftertax)
    gpu_unit_usd: float
    irr_36: float | None
    npv_36: float


def evaluate(a: dict, m, family: str, n: int, location: str, **kw) -> PilotRow | None:
    from .report import measured_inputs
    ps, power, _ = measured_inputs(a, m, family, n)
    if ps is None:
        return None
    s = pilot_scenario(a, family, location, n, kw.pop("price", ps.median), power, **kw)
    r = simulate(s)
    targets = a["pilot"]["payback_targets_months"]
    mp = {t: (max_gpu_price(s, a, t), max_gpu_price(s, a, t, after_tax=True)) for t in targets}
    _, ram = ram_required_gb(a, family, n)
    return PilotRow(family, n, location, s.price_per_gpu_hour, ps.n, ps.basis_note, s.build.capex,
                    s.build.platform_capex, ram, r.month1["host_revenue"], r.month1["electricity"],
                    r.month1["ebitda"], simple_payback_months(s), simple_payback_months(s, True), mp,
                    s.build.gpu_capex / n, r.irr_annual, r.npv)


def _m(x):
    return "–" if x is None else (f"-${-x:,.0f}" if x < 0 else f"${x:,.0f}")


def _mo(x):
    return ">120" if x is None else str(x)


def _p(x):
    return "n/a" if x is None else f"{x * 100:.0f}%"


def build_pilot_report(a: dict, m) -> str:
    from datetime import datetime, timezone
    from .report import measured_inputs
    now = datetime.now(timezone.utc)
    fee = a["market"]["marketplace_fee"]["value"]
    util = a["market"]["utilization"]["base"]
    dec = a["market"]["price_decline_per_year"]["value"]
    targets = a["pilot"]["payback_targets_months"]
    L = [f"# Small pilot viability (1-2 GPUs) — model run {now:%Y-%m-%d %H:%M} UTC", "",
         "Labels: **[M]** measured (Vast.ai listings) · **[A]** assumption · **[E]** model estimate. "
         f"Market data [M]: {m.source}, {m.window}. Listed prices, not transaction prices; occupancy is NOT measured.",
         "",
         f"Base case [A]: utilization {_p(util)}, marketplace fee {_p(fee)} of listed price (conservative bound; "
         f"see docs/phase3_host_research.md), rental price decline {_p(dec)}/yr, no facility rent, existing internet "
         "line (0 USD), no staff, platform sized to Vast's RAM rule (>= 0.95 x VRAM), "
         f"RAM ${a['pilot']['ram_usd_per_gb']}/GB.",
         "**Payback** below = first month with cumulative cash flow >= 0, **no resale credit**. Pre-tax unless "
         "stated.", "",
         "## 1. Acquisition prices used [A] (revalidated 2026-12-19)", "",
         "| GPU | Base $/card | Condition | Range seen | New retail | Confidence |", "|---|---|---|---|---|---|"]
    for f in PILOT_FAMILIES:
        g = a["gpus"][f]
        rng = g.get("price_range_usd")
        L.append(f"| {f} | {_m(g['gpu_unit_usd'])} | {g['condition']} | "
                 f"{_m(rng[0]) + '–' + _m(rng[1]) if rng else '–'} | {_m(g.get('new_unit_usd'))} | {g['confidence']} |")
    L += ["", "Sources are in `src/gpumi/profit/assumptions.toml` (field `source`). Sold prices are used where found; "
          "otherwise asking prices, which overstate transaction prices. No public wholesale/distributor price lists "
          "were found for these cards (quote-only).", ""]

    rows = {(f, n, loc): evaluate(a, m, f, n, loc) for f in PILOT_FAMILIES for n in (1, 2) for loc in ("texas", "mexico")}
    L += ["## 2. One-GPU vs two-GPU pilots (base case)", "",
          "| GPU | N | Location | Price $/GPU-h [M] (n) | CAPEX [E] | of which platform | RAM GB | Host rev/mo [E] "
          "| Electricity/mo [E] | EBITDA/mo [E] | Payback pre-tax [E] | Payback after-tax [E] | IRR 36 mo incl. resale [E] |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for (f, n, loc), r in rows.items():
        if r is None:
            L.append(f"| {f} | {n} | {loc} | no listings | | | | | | | | | |")
            continue
        L.append(f"| {f} | {n} | {loc} | ${r.price:.2f} ({r.price_n}{', fallback' if 'fallback' in r.price_note else ''}) "
                 f"| {_m(r.capex)} | {_m(r.platform)} | {r.ram_gb} | {_m(r.host_rev_month)} | {_m(r.elec_month)} "
                 f"| {_m(r.ebitda_month)} | {_mo(r.payback_pretax)} | {_mo(r.payback_aftertax)} | {_p(r.irr_36)} |")

    L += ["", "## 3. Reverse analysis: maximum GPU price per card for a target payback [E]", "",
          "Highest per-card acquisition price at which cumulative cash flow reaches zero by the target month "
          "(no resale). Platform cost is held fixed. **Headroom** = max price / current base price.", ""]
    for fee_case in (fee, 0.0):
        L += [f"### Fee {_p(fee_case)} of listed price", "",
              "| GPU | N | Location | Current $/card [A] | " + " | ".join(f"Max @{t} mo pre-tax" for t in targets)
              + f" | Max @24 mo after-tax | Headroom @24 mo pre-tax |",
              "|---|---|---|---|" + "---|" * (len(targets) + 2)]
        for (f, n, loc) in rows:
            r = rows[(f, n, loc)] if fee_case == fee else evaluate(a, m, f, n, loc, marketplace_fee=fee_case)
            if r is None:
                continue
            mx = [r.max_price[t][0] for t in targets]
            h = None if r.max_price[24][0] is None else r.max_price[24][0] / r.gpu_unit_usd
            L.append(f"| {f} | {n} | {loc} | {_m(r.gpu_unit_usd)} | " + " | ".join(_m(x) for x in mx)
                     + f" | {_m(r.max_price[24][1])} | {'–' if h is None else f'{h:.2f}x'} |")
        L.append("")
    L += ["`–` = the GPU cannot pay back even at a price of $0 (revenue does not cover electricity, opex and "
          "platform within the period).", ""]

    L += ["### Required rental price at today's card prices [E]", "",
          "Lowest listed $/GPU-hour (base fee, utilization and decline) that pays back the full pilot CAPEX "
          "by the target month, compared with the measured median listing price.", "",
          "| GPU | N | Location | Measured $/GPU-h [M] | " + " | ".join(f"Needed @{t} mo" for t in targets)
          + " | Needed @24 / measured |", "|---|---|---|---|" + "---|" * (len(targets) + 1)]
    for (f, n, loc), r in rows.items():
        if r is None:
            continue
        ps, power, _ = measured_inputs(a, m, f, n)
        s = pilot_scenario(a, f, loc, n, ps.median, power)
        need = {t: required_rental_price(s, t) for t in targets}
        ratio = None if need[24] is None else need[24] / ps.median
        L.append(f"| {f} | {n} | {loc} | ${ps.median:.2f} | " + " | ".join(
            "–" if need[t] is None else f"${need[t]:.2f}" for t in targets) + f" | {'–' if ratio is None else f'{ratio:.1f}x'} |")
    L.append("")

    # one-way sensitivities, Texas
    L += ["## 4. Sensitivities (Texas, pre-tax payback months / max price @24 mo) [E]", "",
          "Each row changes one input from the base case.", ""]
    cases = ([("Base", {})]
             + [(f"Fee {_p(x)}", {"marketplace_fee": x}) for x in (0.0, 0.10, 0.15, 0.25)]
             + [(f"Utilization {_p(x)}", {"utilization": x}) for x in (0.30, 0.45, 0.60, 0.75, 0.90)]
             + [(f"Hardware price {x:+.0%}", {"_hw": x}) for x in (-0.20, 0.20)]
             + [(f"Rental price decline {_p(x)}/yr", {"price_decline_per_year": x}) for x in (0.0, 0.15, 0.30, 0.45)]
             + [("Rental price -25% today", {"_px": -0.25}),
                ("Dedicated internet line", {"dedicated_internet": True}),
                ("RAM $15/GB", {"ram_usd_per_gb": 15}), ("RAM $45/GB", {"ram_usd_per_gb": 45}),
                ("Reuse existing PC (RAM top-up only)", {"reuse_platform": True})])
    for f in PILOT_FAMILIES:
        base1 = rows[(f, 1, "texas")]
        if base1 is None:
            continue
        L += [f"### {f}", "", "| Case | 1 GPU payback | 2 GPU payback | 1 GPU max $/card @24 | 2 GPU max $/card @24 |",
              "|---|---|---|---|---|"]
        for label, ov in cases:
            cells = []
            for n in (1, 2):
                ps, power, _ = measured_inputs(a, m, f, n)
                ov2 = dict(ov)
                hw = ov2.pop("_hw", 0.0)
                px = ov2.pop("_px", 0.0)
                kw = {k: ov2.pop(k) for k in ("dedicated_internet", "ram_usd_per_gb", "reuse_platform") if k in ov2}
                s = pilot_scenario(a, f, "texas", n, ps.median * (1 + px), power,
                                   gpu_unit_usd=a["gpus"][f]["gpu_unit_usd"] * (1 + hw), **kw, **ov2)
                cells.append((simple_payback_months(s), max_gpu_price(s, a, 24)))
            L.append(f"| {label} | {_mo(cells[0][0])} | {_mo(cells[1][0])} | {_m(cells[0][1])} | {_m(cells[1][1])} |")
        L.append("")

    # two-way grid fee x utilization (1 GPU, Texas) for every family
    L += ["## 5. Two-way grid: fee x utilization, 1 GPU in Texas (pre-tax payback months) [E]", ""]
    utils = (0.30, 0.45, 0.60, 0.75, 0.90)
    for f in PILOT_FAMILIES:
        ps, power, _ = measured_inputs(a, m, f, 1)
        if ps is None:
            continue
        L += [f"**{f}** (${ps.median:.2f}/GPU-h, card {_m(a['gpus'][f]['gpu_unit_usd'])})", "",
              "| Fee \\ Util | " + " | ".join(_p(u) for u in utils) + " |", "|---|" + "---|" * len(utils)]
        for fe in (0.0, 0.10, 0.15, 0.25):
            L.append(f"| {_p(fe)} | " + " | ".join(
                _mo(simple_payback_months(pilot_scenario(a, f, "texas", 1, ps.median, power,
                                                         utilization=u, marketplace_fee=fe))) for u in utils) + " |")
        L.append("")
    L += ["## 6. Not captured", "",
          "- Occupancy for a NEW unverified host (likely below market average until reliability > 90% and "
          "verification; Vast reports no expected ramp).",
          "- Payout timing (weekly, first payout up to ~2 weeks), card failures, warranty (used cards have little), "
          "downtime penalties, storage/bandwidth income (small), owner's time.",
          "- Whether the listed price equals what renters pay or what hosts receive (fee uncertainty above).", ""]
    return "\n".join(L)
