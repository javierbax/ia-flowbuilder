from datetime import datetime, timezone

from conftest import Clock, FakeMarket, make_client, make_offer, market_fixture
from gpumi.collector import Collector, merge_bands, row_allowance, split_edge
from gpumi.db import connect
from gpumi.state import MAX_PRICE, State


def collector(settings, market, clock=None):
    return Collector(settings, client=make_client(settings, market), clock=clock or Clock())


def test_full_cycle_writes_datasets_and_is_complete(settings):
    m = FakeMarket(market_fixture())
    res = collector(settings, m).run_cycle()
    assert res.status == "ok"
    assert len(res.sweeps_completed) == 4  # 2 GPUs x 2 states
    con = connect(settings.data_dir)
    # every offer in the fake market was captured despite band_limit=8 (bands were split)
    assert con.execute("SELECT count(DISTINCT offer_id) FROM offers").fetchone()[0] == len(m.offers)
    states = dict(con.execute("SELECT availability_state, count(*) FROM offers GROUP BY 1").fetchall())
    assert states == {"available": 54, "unavailable": 5}
    # rows counted against the quota equal rows served by the API
    led = State(settings.data_dir / "state" / "collector_state.json").data["ledger"]
    assert led["rows"] == m.rows_served == res.rows
    assert con.execute("SELECT count(*) FROM band_runs WHERE saturated").fetchone()[0] > 0
    # raw files exist, IP redacted
    import gzip, json
    raw = list((settings.data_dir / "raw").rglob("*.jsonl.gz"))
    assert raw
    lines = [json.loads(x) for x in gzip.open(raw[0], "rt")]
    line = next(x for x in lines if x["offers"])
    assert "public_ipaddr" not in line["offers"][0] and line["request"]["endpoint"] == "POST /api/v0/bundles/"
    assert "test-secret-key-123" not in gzip.open(raw[0], "rt").read()


def test_second_cycle_skips_fresh_slices(settings):
    m = FakeMarket(market_fixture())
    clock = Clock()
    c = collector(settings, m, clock)
    c.run_cycle()
    served = m.rows_served
    clock.advance(minutes=15)
    res = c.run_cycle()
    assert res.rows == 0 and m.rows_served == served  # nothing overdue yet
    clock.advance(hours=3)
    res = c.run_cycle()
    assert res.rows > 0  # tier A (H100) is due again, tier B (12 h) is not
    con = connect(settings.data_dir)
    assert con.execute("SELECT count(*) FROM sweeps WHERE gpu_name='RTX 4090'").fetchone()[0] == 2


def test_budget_limits_rows_and_sweep_resumes(settings):
    m = FakeMarket(market_fixture())
    clock = Clock()
    c = collector(settings, m, clock)
    res = c.run_cycle(max_rows=20)
    assert res.rows <= 20 + settings.band_limit
    st = State(settings.data_dir / "state" / "collector_state.json")
    assert st.data["sweeps"]  # a sweep is in progress
    for _ in range(10):
        clock.advance(minutes=15)
        c.run_cycle(max_rows=20)
    con = connect(settings.data_dir)
    assert con.execute("SELECT count(*) FROM sweeps").fetchone()[0] == 4
    assert con.execute("SELECT count(DISTINCT offer_id) FROM offers").fetchone()[0] == len(m.offers)


def test_quota_lock_until_reset(settings):
    m = FakeMarket(market_fixture())
    m.failures = ["quota"]
    clock = Clock()
    c = collector(settings, m, clock)
    res = c.run_cycle()
    assert res.status == "quota_exceeded"
    clock.advance(minutes=15)
    res = c.run_cycle()
    assert res.status == "skipped" and len(m.requests) == 1


def test_allowance_spreads_remaining_rows(settings):
    st = State(settings.data_dir / "s.json")
    noon = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    st.add_usage(noon, 9000)
    # 18000 usable - 9000 used = 9000 left over 48 cycles -> 187, capped at max_rows_per_cycle
    settings.max_rows_per_cycle = 1000
    assert row_allowance(settings, st, noon) == 187
    st.add_usage(noon, 9000)
    assert row_allowance(settings, st, noon) == 0


def test_disappearance_is_unknown_not_rented(settings):
    offers = market_fixture()
    m = FakeMarket(offers)
    clock = Clock()
    c = collector(settings, m, clock)
    c.run_cycle()
    m.offers = [o for o in offers if o["machine_id"] != 1001]  # one H100 machine vanishes
    m.offers.append(make_offer(999, 1999, price_per_gpu=2.2))   # a new one appears
    clock.advance(hours=3, minutes=1)
    c.run_cycle()
    con = connect(settings.data_dir)
    t = dict(con.execute("SELECT machine_id, transition FROM machine_transitions "
                         "WHERE slice_key='H100 SXM|available'").fetchall())
    assert t[1001] == "unknown" and t[1999] == "appeared" and t[1002] == "seen"
    assert "rented" not in {v for v in t.values()}


def test_split_and_merge_helpers():
    assert split_edge([1.0, 2.0, 3.0], 0.0, 4.0) == 2.0
    assert split_edge([2.0, 2.0], 2.0, 2.00001) is None          # tied prices: unsplittable
    assert split_edge([5.0, 6.0], 4.0, MAX_PRICE) == 5.5
    edges = [0.0, 1.0, 2.0, 3.0, MAX_PRICE]
    rows = {State.band_key(0.0, 1.0): 1, State.band_key(1.0, 2.0): 2,
            State.band_key(2.0, 3.0): 30, State.band_key(3.0, MAX_PRICE): 1}
    assert merge_bands(edges, rows, 6, 32) == [0.0, 2.0, 3.0, MAX_PRICE]


def test_dq_flags_bad_rows(settings):
    bad = make_offer(1, 1, price_per_gpu=2.0)
    bad["dph_total"] = 2000.0   # above the sanity ceiling
    bad["reliability"] = 3
    m = FakeMarket([bad, make_offer(2, 2, new_api_field=1)])
    settings.tier_b = []
    collector(settings, m).run_cycle()
    con = connect(settings.data_dir)
    checks = {r[0] for r in con.execute('SELECT "check" FROM dq').fetchall()}
    assert {"price_out_of_range", "reliability_out_of_range", "schema_new_field"} <= checks
