import math
from dataclasses import replace

import pytest

from gpumi.profit.model import HOURS_PER_MONTH, load_assumptions
from gpumi.profit.pilot import (cumulative_at, max_gpu_price, pilot_scenario, ram_required_gb,
                                required_rental_price, simple_payback_months, with_gpu_price)


@pytest.fixture(scope="module")
def a():
    return load_assumptions()


def test_ram_rule_follows_vast_minimum(a):
    need, installed = ram_required_gb(a, "RTX PRO 6000", 2)
    assert need == pytest.approx(0.95 * 96 * 2)
    assert installed == 192
    assert ram_required_gb(a, "RTX 4090", 1)[1] == 32


def test_pilot_has_no_facility_or_internet_cost_by_default(a):
    s = pilot_scenario(a, "RTX 4090", "texas", 1, 0.5, 450)
    assert s.internet_usd_month == 0 and s.labor_usd_month == 0
    s2 = pilot_scenario(a, "RTX 4090", "texas", 1, 0.5, 450, dedicated_internet=True)
    assert s2.internet_usd_month == a["locations"]["texas"]["internet_usd_month"]


def test_simple_payback_hand_computed(a):
    # flat price, no fee, no opex: payback = ceil(capex / monthly EBITDA)
    s = pilot_scenario(a, "RTX 4090", "texas", 1, 1.0, 450, utilization=1.0, marketplace_fee=0.0,
                       price_decline_per_year=0.0, maintenance_frac_year=0.0, insurance_frac_year=0.0,
                       electricity_usd_kwh=0.0)
    ebitda = 1.0 * HOURS_PER_MONTH
    assert simple_payback_months(s) == math.ceil(s.build.capex / ebitda)


def test_max_gpu_price_breaks_even_at_target(a):
    s = pilot_scenario(a, "RTX 5090", "texas", 2, 1.2, 575)
    p18, p24, p36 = (max_gpu_price(s, a, t) for t in (18, 24, 36))
    assert p18 < p24 < p36
    assert cumulative_at(with_gpu_price(s, a, p24), 24) == pytest.approx(0, abs=1.0)
    assert cumulative_at(with_gpu_price(s, a, p24 * 1.01), 24) < 0


def test_max_gpu_price_none_when_platform_never_pays(a):
    s = pilot_scenario(a, "RTX 3090", "texas", 1, 0.05, 350)
    assert max_gpu_price(s, a, 24) is None


def test_with_gpu_price_recomputes_import(a):
    s = pilot_scenario(a, "RTX 4090", "mexico", 2, 0.5, 450)
    s2 = with_gpu_price(s, a, 1000)
    imp = a["locations"]["mexico"]["import_cost_fraction"]
    assert s2.build.gpu_capex == 2000
    assert s2.build.import_capex == pytest.approx((2000 + s.build.platform_capex) * imp)


def test_required_rental_price_consistent(a):
    s = pilot_scenario(a, "RTX 4090", "texas", 1, 0.44, 450)
    p = required_rental_price(s, 24)
    assert cumulative_at(replace(s, price_per_gpu_hour=p), 24) == pytest.approx(0, abs=1.0)
    assert p > 0.44  # sanity for today's inputs: base case does not pay back in 24 months


def test_after_tax_never_beats_pretax(a):
    s = pilot_scenario(a, "RTX PRO 6000", "mexico", 1, 1.4, 600)
    assert max_gpu_price(s, a, 24, after_tax=True) <= max_gpu_price(s, a, 24) + 1e-6
