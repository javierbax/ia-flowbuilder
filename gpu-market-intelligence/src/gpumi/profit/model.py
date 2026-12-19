"""Monthly cash-flow model for one GPU node rented on Vast.ai.

Inputs are tagged by origin in the outputs:
  [M] measured  - Vast.ai listing prices and GPU power limits from collected data
  [A] assumption - values in assumptions.toml (sourced or author estimates)
  [E] estimate  - computed by this model from [M] and [A]
"""
from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass, field, replace
from pathlib import Path

HOURS_PER_MONTH = 730.0
DEFAULT_ASSUMPTIONS = Path(__file__).with_name("assumptions.toml")


def load_assumptions(path: Path | None = None) -> dict:
    with open(path or DEFAULT_ASSUMPTIONS, "rb") as f:
        return tomllib.load(f)


def electricity_rate(a: dict, location: str) -> tuple[float, str]:
    """USD per kWh for a location, with a short derivation note."""
    loc = a["locations"][location]
    v = loc["electricity_usd_per_kwh"]
    if v != "derived":
        return float(v), f"{v:.3f} USD/kWh"
    c = loc["electricity_components"]
    energy = (c["share_base"] * c["energy_base_mxn"] + c["share_intermedia"] * c["energy_intermedia_mxn"]
              + c["share_punta"] * c["energy_punta_mxn"])
    dist = c["distribution_mxn_kw_month"] / HOURS_PER_MONTH  # flat 24/7 load: 1 kW demand = 730 kWh/month
    mxn = energy + dist + c["other_charges_mxn_kwh"]
    usd = mxn / c["fx_mxn_per_usd"]
    return usd, (f"{mxn:.3f} MXN/kWh = energy {energy:.3f} + distribution {dist:.3f} + other "
                 f"{c['other_charges_mxn_kwh']:.2f}, at {c['fx_mxn_per_usd']} MXN/USD")


@dataclass
class Build:
    family: str
    n_gpus: int
    build: str                 # "pcie" | "hgx"
    gpu_capex: float
    platform_capex: float
    import_capex: float
    feasible: bool = True
    note: str = ""

    @property
    def capex(self) -> float:
        return self.gpu_capex + self.platform_capex + self.import_capex


def make_build(a: dict, family: str, n: int, location: str, used_system: bool = False) -> Build:
    g = a["gpus"][family]
    imp = a["locations"][location]["import_cost_fraction"]
    if g["build"] == "hgx":
        system = g.get("system_used_usd") if used_system and g.get("system_used_usd") else g["system_usd"]
        feasible = n == 8
        note = "HGX/SXM systems come as 8-GPU baseboards only" if not feasible else ""
        b = Build(family, n, "hgx", system, 0.0, system * imp, feasible, note)
    else:
        plat = a["platform_usd"][f"pcie_{n}"]
        gpus = g["gpu_unit_usd"] * n
        note = ""
        if n == 8 and family in ("RTX 3090", "RTX 4090", "RTX 5090"):
            note = "8 consumer cards need a special chassis (blower or riser build); availability not verified"
        b = Build(family, n, "pcie", gpus, plat, (gpus + plat) * imp, True, note)
    return b


@dataclass
class Scenario:
    family: str
    location: str
    n_gpus: int
    build: Build
    price_per_gpu_hour: float          # [M] listing price (USD/GPU-hour, renter side)
    gpu_power_w: float                 # [M] gpu_max_power (or spec if no data)
    utilization: float                 # [A]
    marketplace_fee: float             # [A]
    price_decline_per_year: float      # [A]
    electricity_usd_kwh: float         # [A]
    pue: float                         # [A]
    node_overhead_w: float             # [A]
    load_when_rented: float
    load_when_idle: float
    node_idle_fraction: float
    internet_usd_month: float
    maintenance_frac_year: float
    insurance_frac_year: float
    labor_usd_month: float
    income_tax_rate: float
    tax_depreciation: str
    discount_rate: float
    horizon_months: int
    resale_fraction: float
    provenance: dict = field(default_factory=dict)


def make_scenario(a: dict, family: str, location: str, n: int, price: float, gpu_power_w: float,
                  utilization: float | None = None, **overrides) -> Scenario:
    loc = a["locations"][location]
    pw = a["power"]
    b = overrides.pop("build", None) or make_build(a, family, n, location)
    overhead_key = f"pcie_{n}" if b.build == "pcie" else ("hgx_8_b200" if family == "B200" else "hgx_8_h100")
    rate, _ = electricity_rate(a, location)
    s = Scenario(
        family=family, location=location, n_gpus=n, build=b, price_per_gpu_hour=price, gpu_power_w=gpu_power_w,
        utilization=a["market"]["utilization"]["base"] if utilization is None else utilization,
        marketplace_fee=a["market"]["marketplace_fee"]["value"],
        price_decline_per_year=a["market"]["price_decline_per_year"]["value"],
        electricity_usd_kwh=rate, pue=loc["pue"], node_overhead_w=pw["node_overhead_w"][overhead_key],
        load_when_rented=pw["load_when_rented"], load_when_idle=pw["load_when_idle"],
        node_idle_fraction=pw["node_idle_fraction"], internet_usd_month=loc["internet_usd_month"],
        maintenance_frac_year=a["opex"]["maintenance_fraction_of_capex_per_year"],
        insurance_frac_year=a["opex"]["insurance_fraction_of_capex_per_year"],
        labor_usd_month=a["opex"]["labor_usd_month"], income_tax_rate=loc["income_tax_rate"],
        tax_depreciation=loc["tax_depreciation"], discount_rate=loc["discount_rate"],
        horizon_months=int(a["finance"]["horizon_years"] * 12),
        resale_fraction=a["finance"]["resale_fraction_at_end"],
    )
    return replace(s, **overrides) if overrides else s


# ---------------------------------------------------------------------------------------------
def tax_depreciation_schedule(method: str, basis: float, months: int) -> list[float]:
    if method == "bonus_100":
        return [basis] + [0.0] * (months - 1)
    if method == "straight_line_5y":
        per = basis / 60
        return [per if m < 60 else 0.0 for m in range(months)]
    if method.startswith("straight_line_rate_"):
        rate = float(method.rsplit("_", 1)[1])
        per = basis * rate / 12
        out, left = [], basis
        for _ in range(months):
            d = min(per, left)
            out.append(d)
            left -= d
        return out
    if method == "none":
        return [0.0] * months
    raise ValueError(f"unknown depreciation method {method}")


def node_power_kw(s: Scenario) -> float:
    """Average wall power (kW) including cooling (PUE), at the scenario's utilization."""
    u = s.utilization
    gpu_w = s.n_gpus * s.gpu_power_w * (u * s.load_when_rented + (1 - u) * s.load_when_idle)
    node_w = s.node_overhead_w * (u + (1 - u) * s.node_idle_fraction)
    return (gpu_w + node_w) * s.pue / 1000


@dataclass
class Result:
    scenario: Scenario
    cash_flows: list[float]            # after-tax, index 0 = purchase month
    pretax_cash_flows: list[float]
    month1: dict
    npv: float
    irr_annual: float | None
    irr_pretax_annual: float | None
    payback_months: int | None
    roi: float
    total_net_profit: float
    resale_value: float
    book_depreciation_month: float


def simulate(s: Scenario, metrics: bool = True) -> Result:
    """metrics=False skips NPV/IRR (cash flows only), for inner loops."""
    capex = s.build.capex
    months = s.horizon_months
    kw = node_power_kw(s)
    elec_month = kw * HOURS_PER_MONTH * s.electricity_usd_kwh
    fixed_month = (s.internet_usd_month + capex * (s.maintenance_frac_year + s.insurance_frac_year) / 12
                   + s.labor_usd_month)
    dep = tax_depreciation_schedule(s.tax_depreciation, capex, months)
    resale = capex * s.resale_fraction
    cfs, pre = [-capex], [-capex]
    nol = 0.0
    m1 = {}
    for m in range(months):
        price = s.price_per_gpu_hour * (1 - s.price_decline_per_year) ** (m / 12)
        gross = s.n_gpus * price * HOURS_PER_MONTH * s.utilization
        revenue = gross * (1 - s.marketplace_fee)
        ebitda = revenue - elec_month - fixed_month
        taxable = ebitda - dep[m]
        if taxable < 0:
            nol += -taxable
            tax = 0.0
        else:
            used = min(nol, taxable)
            nol -= used
            tax = (taxable - used) * s.income_tax_rate
        cf = ebitda - tax
        pcf = ebitda
        if m == months - 1:
            basis_left = capex - sum(dep)
            gain = resale - basis_left
            tax_on_sale = max(0.0, gain - nol) * s.income_tax_rate if gain > 0 else 0.0
            cf += resale - tax_on_sale
            pcf += resale
        cfs.append(cf)
        pre.append(pcf)
        if m == 0:
            m1 = {"gross_renter_revenue": gross, "marketplace_fee": gross - revenue, "host_revenue": revenue,
                  "electricity": elec_month, "fixed_opex": fixed_month, "ebitda": ebitda,
                  "avg_power_kw": kw, "kwh": kw * HOURS_PER_MONTH,
                  "electricity_per_rented_gpu_hour": elec_month / (s.n_gpus * HOURS_PER_MONTH * s.utilization)
                  if s.utilization > 0 else float("inf")}
    r_m = (1 + s.discount_rate) ** (1 / 12) - 1
    npv_v = npv(r_m, cfs) if metrics else float("nan")
    cum, payback = 0.0, None
    for i, c in enumerate(cfs):
        cum += c
        if i > 0 and cum >= 0 and payback is None:
            payback = i
    total = sum(cfs)
    return Result(s, cfs, pre, m1, npv_v, annualize(irr(cfs)) if metrics else None,
                  annualize(irr(pre)) if metrics else None, payback,
                  total / capex if capex else float("nan"), total, resale, (capex - resale) / months)


def npv(rate_m: float, cfs: list[float]) -> float:
    return sum(c / (1 + rate_m) ** i for i, c in enumerate(cfs))


def irr(cfs: list[float]) -> float | None:
    """Monthly IRR by bisection; None when cash flows never change sign or no root in range."""
    lo, hi = -0.95, 10.0
    f_lo, f_hi = npv(lo, cfs), npv(hi, cfs)
    if math.isnan(f_lo) or f_lo * f_hi > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        f = npv(mid, cfs)
        if abs(f) < 1e-7:
            return mid
        if f_lo * f < 0:
            hi, f_hi = mid, f
        else:
            lo, f_lo = mid, f
    return (lo + hi) / 2


def annualize(r_m: float | None) -> float | None:
    return None if r_m is None else (1 + r_m) ** 12 - 1


def breakeven(s: Scenario, field_name: str, lo: float, hi: float) -> float | None:
    """Value of `field_name` (utilization or price) where after-tax NPV = 0."""
    f = lambda x: simulate(replace(s, **{field_name: x})).npv
    f_lo, f_hi = f(lo), f(hi)
    if f_lo > 0:
        return lo
    if f_hi < 0:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2
