"""Profitability report: scenario grid + sensitivities, in Markdown."""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone

from .market import SIZES, MarketInputs
from .model import breakeven, electricity_rate, make_build, make_scenario, simulate

FAMILIES = ["RTX 3090", "RTX 4090", "RTX 5090", "RTX PRO 6000", "L40S", "A100", "H100", "H200", "B200"]
LOCATIONS = ["texas", "mexico"]


def measured_inputs(a: dict, m: MarketInputs, family: str, n: int):
    g = a["gpus"][family]
    names = g["market_names"]
    basis = a["market"]["price_basis"]["value"]
    size = n if g["build"] == "pcie" else 8
    ps = m.price(names, size, basis)
    pw, pw_n = m.power_w(names)
    power = pw if pw else g["spec_power_w"]
    power_src = f"[M] median gpu_max_power of {pw_n} listings" if pw else "[A] spec sheet (no listings)"
    return ps, power, power_src


def scenario_for(a, m, family, location, n, **kw):
    ps, power, _ = measured_inputs(a, m, family, n)
    if ps is None:
        return None
    return make_scenario(a, family, location, n, ps.median, power, **kw)


def fmt_money(x):
    if x is None:
        return "–"
    return f"-${-x:,.0f}" if x < 0 else f"${x:,.0f}"


def fmt_pct(x):
    return "n/a" if x is None else f"{x * 100:.0f}%"


def build_report(a: dict, m: MarketInputs) -> str:
    now = datetime.now(timezone.utc)
    fee = a["market"]["marketplace_fee"]["value"]
    u = a["market"]["utilization"]
    basis = a["market"]["price_basis"]["value"]
    L = [f"# GPU hosting profitability on Vast.ai — model run {now:%Y-%m-%d %H:%M} UTC", "",
         "Labels: **[M]** measured from Vast.ai listings · **[A]** assumption (sourced or author estimate, see "
         "register below) · **[E]** model estimate from [M] and [A].", "",
         f"Market data [M]: {m.source}, {m.window}. Prices are **listed** prices ({basis.replace('_', ' ')}), "
         "not confirmed transaction prices. Occupancy is **not measured**; it is an assumption.", "",
         "## 1. Base case: one node per model, configuration and location", "",
         f"Utilization {fmt_pct(u['base'])} [A] · marketplace fee {fmt_pct(fee)} [A] · rental price decline "
         f"{fmt_pct(a['market']['price_decline_per_year']['value'])}/yr [A] · horizon "
         f"{a['finance']['horizon_years']} years · resale {fmt_pct(a['finance']['resale_fraction_at_end'])} of CAPEX [A].",
         "",
         "| Model | GPUs | Location | Price $/GPU-h [M] | CAPEX [A] | Host revenue/mo [E] | Electricity/mo [E] "
         "| EBITDA/mo [E] | Payback [E] | IRR after tax [E] | NPV @12% [E] | ROI [E] | Break-even utilization [E] |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    notes = set()
    for fam in FAMILIES:
        for n in SIZES:
            for loc in LOCATIONS:
                b = make_build(a, fam, n, loc)
                if not b.feasible:
                    continue
                if b.note:
                    notes.add(f"{fam} ×{n}: {b.note}")
                s = scenario_for(a, m, fam, loc, n)
                if s is None:
                    L.append(f"| {fam} | {n} | {loc} | no data | | | | | | | | | |")
                    continue
                r = simulate(s)
                be = breakeven(s, "utilization", 0.0, 1.0)
                ps, _, _ = measured_inputs(a, m, fam, n)
                price_note = "" if ps.basis_note.startswith(str(n if b.build == "pcie" else 8)) else "*"
                L.append(f"| {fam} | {n} | {a['locations'][loc]['label'].split(',')[0]} | "
                         f"{s.price_per_gpu_hour:.3f}{price_note} (n={ps.n}) | {fmt_money(b.capex)} | "
                         f"{fmt_money(r.month1['host_revenue'])} | {fmt_money(r.month1['electricity'])} | "
                         f"{fmt_money(r.month1['ebitda'])} | "
                         f"{(str(r.payback_months) + ' mo') if r.payback_months else '> horizon'} | "
                         f"{fmt_pct(r.irr_annual)} | {fmt_money(r.npv)} | {fmt_pct(r.roi)} | "
                         f"{'> 100%' if be is None else fmt_pct(be)} |")
    L += ["", "`*` price from all offer sizes of that model (fewer than 3 listings of that exact size).",
          "HGX models (H100, H200, B200) are only built as 8-GPU systems and priced with SXM listings.", ""]
    L += [f"- {x}" for x in sorted(notes)]

    # ---- Sensitivities for a few representative builds ------------------------------------
    picks = [("RTX 4090", 8), ("RTX 5090", 8), ("RTX PRO 6000", 8), ("H100", 8), ("H200", 8), ("B200", 8)]
    L += ["", "## 2. Sensitivity: utilization [A] (after-tax IRR / NPV, Texas vs Mexico)", "",
          "| Build | " + " | ".join(f"util {fmt_pct(x)}" for x in (u["low"], u["base"], u["high"])) + " |",
          "|---|---|---|---|"]
    for fam, n in picks:
        cells = []
        for x in (u["low"], u["base"], u["high"]):
            parts = []
            for loc in LOCATIONS:
                s = scenario_for(a, m, fam, loc, n, utilization=x)
                r = simulate(s)
                parts.append(f"{'TX' if loc == 'texas' else 'MX'} {fmt_pct(r.irr_annual)} / {fmt_money(r.npv)}")
            cells.append("<br>".join(parts))
        L.append(f"| {fam} ×{n} | " + " | ".join(cells) + " |")

    L += ["", "## 3. Sensitivity: other key assumptions (Texas, base utilization, after-tax IRR)", "",
          "| Build | Base | Fee 0% | Price −25% | No price decline | Price decline 30%/yr | Resale 15% | Resale 50% "
          "| Industrial power rate | 5-yr straight-line tax depreciation |", "|---|---|---|---|---|---|---|---|---|---|"]
    for fam, n in picks:
        s = scenario_for(a, m, fam, "texas", n)
        alts = [s, replace(s, marketplace_fee=0.0), replace(s, price_per_gpu_hour=s.price_per_gpu_hour * 0.75),
                replace(s, price_decline_per_year=0.0), replace(s, price_decline_per_year=0.30),
                replace(s, resale_fraction=a["finance"]["resale_fraction_low"]),
                replace(s, resale_fraction=a["finance"]["resale_fraction_high"]),
                replace(s, electricity_usd_kwh=a["locations"]["texas"]["electricity_alt_usd_per_kwh"]),
                replace(s, tax_depreciation=a["locations"]["texas"]["tax_depreciation_alt"])]
        L.append(f"| {fam} ×{n} | " + " | ".join(fmt_pct(simulate(x).irr_annual) for x in alts) + " |")

    # ---- Price basis comparison ------------------------------------------------------------
    L += ["", "## 4. Measured listing prices by offer size [M] ($/GPU-hour, median, n listings)", "",
          "Available = could be rented at observation time; unavailable = listed but not rentable (rented, reserved "
          "or blocked; cause not exposed).", "",
          "| Model (API names) | Basis | 1 GPU | 2 GPU | 4 GPU | 8 GPU | GPU power limit [M] |", "|---|---|---|---|---|---|---|"]
    for fam in FAMILIES:
        names = a["gpus"][fam]["market_names"]
        pw, pw_n = m.power_w(names)
        for i, bs in enumerate(("all_listings", "available_listings", "unavailable_listings")):
            t = m.by_size_table(names, bs)
            cells = [f"{t[k].median:.3f} ({t[k].n})" if t[k] else "–" for k in SIZES]
            pcell = (f"{pw:.0f} W (n={pw_n})" if pw else "–") if i == 0 else ""
            L.append(f"| {fam if i == 0 else ''} {('(' + ', '.join(names) + ')') if i == 0 else ''} | "
                     f"{bs.split('_')[0]} | " + " | ".join(cells) + f" | {pcell} |")

    # ---- Example cash-flow breakdown -------------------------------------------------------
    L += ["", "## 5. Worked example (first month, base case)", ""]
    for fam, n, loc in (("RTX 5090", 8, "texas"), ("RTX 5090", 8, "mexico"), ("H200", 8, "texas")):
        s = scenario_for(a, m, fam, loc, n)
        r = simulate(s)
        x = r.month1
        L += [f"**{fam} ×{n}, {a['locations'][loc]['label']}** — CAPEX {fmt_money(s.build.capex)} "
              f"(GPUs {fmt_money(s.build.gpu_capex)}, platform {fmt_money(s.build.platform_capex)}, "
              f"import/freight {fmt_money(s.build.import_capex)})", "",
              f"- Renter-side revenue: {n} GPUs × ${s.price_per_gpu_hour:.3f}/h [M] × 730 h × {fmt_pct(s.utilization)} "
              f"[A] = {fmt_money(x['gross_renter_revenue'])}",
              f"- Marketplace fee {fmt_pct(s.marketplace_fee)} [A]: −{fmt_money(x['marketplace_fee'])} → host revenue "
              f"{fmt_money(x['host_revenue'])}",
              f"- Power: {x['avg_power_kw']:.2f} kW average incl. PUE {s.pue} → {x['kwh']:,.0f} kWh × "
              f"${s.electricity_usd_kwh:.3f}/kWh = −{fmt_money(x['electricity'])} "
              f"(${x['electricity_per_rented_gpu_hour']:.3f} per rented GPU-hour)",
              f"- Internet, maintenance, insurance: −{fmt_money(x['fixed_opex'])}",
              f"- EBITDA {fmt_money(x['ebitda'])}/month; book depreciation {fmt_money(r.book_depreciation_month)}/month "
              f"(straight-line to resale value {fmt_money(r.resale_value)})",
              f"- After tax over {s.horizon_months} months: net {fmt_money(r.total_net_profit)}, IRR {fmt_pct(r.irr_annual)} "
              f"(pre-tax {fmt_pct(r.irr_pretax_annual)}), payback "
              f"{(str(r.payback_months) + ' months') if r.payback_months else 'not within horizon'}", ""]

    # ---- Assumptions register --------------------------------------------------------------
    L += ["## 6. Assumptions register [A]", ""]
    for loc in LOCATIONS:
        rate, how = electricity_rate(a, loc)
        L.append(f"- Electricity {a['locations'][loc]['label']}: **${rate:.3f}/kWh** ({how})")
    for section, key in (("market", "marketplace_fee"), ("market", "utilization"), ("market", "price_decline_per_year"),
                         ("market", "price_basis")):
        v = a[section][key]
        val = v.get("value", {k: v[k] for k in ("low", "base", "high") if k in v})
        L.append(f"- {key}: **{val}** — {v['kind']}, confidence {v['confidence']}, {v['as_of']}. {v['source']}")
    for sec in ("power", "opex", "finance", "platform_usd"):
        v = a[sec]
        vals = {k: x for k, x in v.items() if k not in ("kind", "confidence", "as_of", "source")}
        L.append(f"- {sec}: {vals} — {v['kind']}, confidence {v['confidence']}. {v['source']}")
    for loc in LOCATIONS:
        v = a["locations"][loc]
        L.append(f"- {v['label']}: PUE {v['pue']}, internet ${v['internet_usd_month']}/mo, import cost "
                 f"{fmt_pct(v['import_cost_fraction'])}, income tax {fmt_pct(v['income_tax_rate'])}, tax depreciation "
                 f"`{v['tax_depreciation']}`, discount rate {fmt_pct(v['discount_rate'])}. Sources: "
                 + v["source"].replace("\n", " "))
    L += ["", "| Model | Hardware price [A] | Condition | Confidence | Source |", "|---|---|---|---|---|"]
    for fam in FAMILIES:
        g = a["gpus"][fam]
        price = f"${g['system_usd']:,} per 8-GPU system" if g["build"] == "hgx" else f"${g['gpu_unit_usd']:,} per card"
        L.append(f"| {fam} | {price} | {g['condition']} | {g['confidence']} | {g['source']} |")
    L += ["", "## 7. What this model does not capture", "",
          "- Real occupancy: Vast.ai exposes no confirmed rental data for non-host accounts; utilization is assumed.",
          "- Transaction prices, discounts for reserved rentals, interruptible (bid) income, storage and bandwidth income.",
          "- Downtime, verification delays, reliability penalties, hardware failures beyond the maintenance allowance.",
          "- Financing costs, working capital, Mexican IVA timing, PTU, Texas franchise tax, state sales tax on hardware.",
          "- Colocation (the model assumes an owned/rented site with its own cooling, at the PUE shown).", ""]
    return "\n".join(L)
