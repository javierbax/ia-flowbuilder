from dataclasses import replace

import pytest

from gpumi.profit.market import MarketInputs, _clean
from gpumi.profit.model import (annualize, breakeven, electricity_rate, irr, load_assumptions, make_build,
                                make_scenario, npv, simulate, tax_depreciation_schedule)

A = load_assumptions()


def test_irr_known_case():
    # -100 then +110 one period later -> 10% per period
    assert irr([-100, 110]) == pytest.approx(0.10, abs=1e-6)
    assert irr([100, 50]) is None  # no sign change
    r = irr([-1000] + [100] * 12)
    assert npv(r, [-1000] + [100] * 12) == pytest.approx(0, abs=1e-4)
    assert annualize(0.01) == pytest.approx(1.01 ** 12 - 1)


def test_depreciation_schedules():
    assert sum(tax_depreciation_schedule("bonus_100", 1200, 36)) == 1200
    assert tax_depreciation_schedule("bonus_100", 1200, 36)[0] == 1200
    sl = tax_depreciation_schedule("straight_line_5y", 6000, 36)
    assert sl[0] == 100 and sum(sl) == pytest.approx(3600)
    mx = tax_depreciation_schedule("straight_line_rate_0.30", 1000, 48)
    assert mx[0] == pytest.approx(25) and sum(mx) == pytest.approx(1000)


def test_mexico_electricity_is_derived_from_components():
    usd, note = electricity_rate(A, "mexico")
    c = A["locations"]["mexico"]["electricity_components"]
    mxn = (0.25 * c["energy_base_mxn"] + 0.65 * c["energy_intermedia_mxn"] + 0.10 * c["energy_punta_mxn"]
           + c["distribution_mxn_kw_month"] / 730 + c["other_charges_mxn_kwh"])
    assert usd == pytest.approx(mxn / c["fx_mxn_per_usd"])
    assert "MXN/kWh" in note
    assert electricity_rate(A, "texas")[0] == 0.09


def test_builds():
    assert not make_build(A, "H100", 4, "texas").feasible       # HGX only as 8
    assert make_build(A, "H100", 8, "texas").capex == 285000
    mx = make_build(A, "RTX 4090", 4, "mexico")
    assert mx.import_capex == pytest.approx((4 * A["gpus"]["RTX 4090"]["gpu_unit_usd"] + 6000) * 0.05)
    assert "chassis" in make_build(A, "RTX 5090", 8, "texas").note


def scen(**kw):
    return make_scenario(A, "RTX 4090", "texas", 4, 0.45, 450, **kw)


def test_hand_computed_month1():
    s = scen(utilization=0.5, marketplace_fee=0.25)
    r = simulate(s)
    gross = 4 * 0.45 * 730 * 0.5
    assert r.month1["host_revenue"] == pytest.approx(gross * 0.75)
    gpu_w = 4 * 450 * (0.5 * 0.85 + 0.5 * 0.10)
    node_w = 500 * (0.5 + 0.5 * 0.5)
    kwh = (gpu_w + node_w) * 1.3 / 1000 * 730
    assert r.month1["electricity"] == pytest.approx(kwh * 0.09)
    assert len(r.cash_flows) == 37 and r.cash_flows[0] == -s.build.capex


def test_monotonic_in_utilization_and_fee():
    lo, hi = simulate(scen(utilization=0.3)), simulate(scen(utilization=0.9))
    assert hi.npv > lo.npv
    assert simulate(scen(marketplace_fee=0.0)).npv > simulate(scen(marketplace_fee=0.25)).npv


def test_losses_carry_forward_and_no_negative_tax():
    s = scen(utilization=0.9, income_tax_rate=0.3, tax_depreciation="bonus_100")
    r = simulate(s)
    pre_tax_total = sum(r.pretax_cash_flows)
    # with bonus depreciation the capex is deducted; tax can never exceed rate * pre-tax profit
    assert sum(r.cash_flows) >= pre_tax_total - 0.3 * max(0, pre_tax_total) - 1e-6
    assert all(c >= p - 1e-6 for c, p in zip(r.cash_flows[1:3], r.pretax_cash_flows[1:3]))  # no tax while NOL


def test_breakeven_utilization():
    s = scen()
    be = breakeven(s, "utilization", 0.0, 1.0)
    if be is not None and 0 < be < 1:
        assert simulate(replace(s, utilization=be)).npv == pytest.approx(0, abs=1.0)


def test_market_uses_exact_names_only():
    rows = _clean([
        {"gpu_name": "H100 SXM", "num_gpus": 8, "dph_total": 8 * 2.5, "rentable": True, "gpu_max_power": 700, "machine_id": 1},
        {"gpu_name": "H100 SXM", "num_gpus": 8, "dph_total": 8 * 2.7, "rentable": False, "gpu_max_power": 700, "machine_id": 2},
        {"gpu_name": "H100 SXM", "num_gpus": 8, "dph_total": 8 * 2.9, "rentable": True, "gpu_max_power": 700, "machine_id": 3},
        {"gpu_name": "H100 PCIE", "num_gpus": 1, "dph_total": 1.5, "rentable": True, "gpu_max_power": 350, "machine_id": 4},
    ])
    m = MarketInputs("t", "t", rows)
    ps = m.price(["H100 SXM"], 8, "all_listings")
    assert ps.median == pytest.approx(2.7) and ps.n == 3
    assert m.price(["H100 SXM"], 8, "available_listings").n == 2
    assert m.price(["H100 SXM"], 1, "all_listings").basis_note.startswith("all offer sizes")
    assert m.power_w(["H100 SXM"]) == (700, 3)
