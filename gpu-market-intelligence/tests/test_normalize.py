from datetime import datetime, timezone

from conftest import make_offer
from gpumi.normalize import COLUMNS, gpu_family, normalize_offer, parse_geolocation, redact


def norm(o):
    return normalize_offer(o, observed_at=datetime(2026, 12, 19, tzinfo=timezone.utc), cycle_id="c",
                           slice_key="k", sweep_id="s", band_lo=0, band_hi=10)


def test_derived_fields():
    r = norm(make_offer(1, 42, num_gpus=2, total=8, price_per_gpu=2.5))
    assert r["price_per_gpu_hour"] == 2.5
    assert r["machine_total_gpus"] == 8
    assert r["availability_state"] == "available"
    assert r["country_code"] == "US" and r["region"] == "Texas"
    assert r["duration_days"] == 568910.0 / 86400
    assert set(r) == set(COLUMNS)


def test_unavailable_is_never_called_rented():
    r = norm(make_offer(1, 42, rentable=False))
    assert r["availability_state"] == "unavailable"


def test_missing_values_stay_null():
    o = make_offer(1, 42)
    del o["rentable"]
    o["gpu_frac"] = None
    r = norm(o)
    assert r["availability_state"] is None and r["machine_total_gpus"] is None


def test_geolocation_parsing():
    assert parse_geolocation("China, CN") == ("China", "CN")
    assert parse_geolocation("US") == (None, "US")
    assert parse_geolocation("Nuevo Leon, Mexico, MX") == ("Nuevo Leon, Mexico", "MX")
    assert parse_geolocation(None) == (None, None)


def test_families():
    assert gpu_family("RTX 4090D") == "RTX 4090"
    assert gpu_family("RTX PRO 6000 Max-Q") == "RTX PRO 6000"
    assert gpu_family("H200 NVL") == "H200"
    assert gpu_family("A100X") is None
    assert gpu_family("L40") is None


def test_redaction():
    assert "public_ipaddr" not in redact(make_offer(1, 2), ("public_ipaddr",))
