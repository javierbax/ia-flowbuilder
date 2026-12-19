"""Command line: `gpumi <command>` (or `python -m gpumi`)."""
from __future__ import annotations

import argparse
import logging
import signal
import sys
import time
from datetime import datetime, timezone

from .collector import Collector, overdue_score, row_allowance, slice_specs
from .config import Settings
from .logs import log, setup_logging
from .state import State

logger = logging.getLogger("gpumi.cli")


def cmd_collect_once(s: Settings, args) -> int:
    res = Collector(s).run_cycle(max_rows=args.max_rows)
    print(f"cycle {res.cycle_id}: status={res.status} rows={res.rows}/{res.allowance} calls={res.calls} "
          f"offers={res.offers_written} sweeps_completed={len(res.sweeps_completed)} {res.message}")
    return 0 if res.status in ("ok", "skipped", "quota_exceeded") else 1


def cmd_run(s: Settings, args) -> int:
    stop = {"flag": False}

    def _stop(signum, _frame):
        stop["flag"] = True
        log(logger, logging.INFO, "shutdown_requested", signal=signum)

    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)
    collector = Collector(s)
    log(logger, logging.INFO, "collector_started", interval_s=s.interval_seconds)
    while not stop["flag"]:
        try:
            collector.run_cycle()
        except Exception as e:  # keep the service alive; the error is logged with its traceback
            logger.exception("cycle_failed", extra={"fields": {"error": type(e).__name__}})
        # sleep until the next interval boundary (e.g. :00, :15, :30, :45)
        now = time.time()
        wake = (int(now) // s.interval_seconds + 1) * s.interval_seconds
        while not stop["flag"] and time.time() < wake:
            time.sleep(min(5, wake - time.time()))
    log(logger, logging.INFO, "collector_stopped")
    return 0


def cmd_status(s: Settings, args) -> int:
    now = datetime.now(timezone.utc)
    state = State(s.data_dir / "state" / "collector_state.json")
    led = state.ledger(now)
    print(f"UTC now:            {now:%Y-%m-%d %H:%M}")
    print(f"auth:               {'VAST_API_KEY set' if s.api_key else 'no key in env (proxy may inject one)'}")
    print(f"rows used today:    {led['rows']} / {s.usable_daily_rows} usable ({s.daily_row_quota} quota), "
          f"{led['calls']} calls")
    print(f"quota locked until: {led.get('locked_until') or '-'}")
    print(f"next cycle budget:  {row_allowance(s, state, now)} rows")
    print("\nslice                                   overdue  last completed        last rows  bands  in progress")
    for sp in sorted(slice_specs(s), key=lambda x: -min(overdue_score(x, state.slice(x.key), now), 1e9)):
        st = state.slice(sp.key)
        score = overdue_score(sp, st, now)
        sw = state.data["sweeps"].get(sp.key)
        prog = f"{len(sw['pending'])} bands left" if sw else ""
        print(f"{sp.key:38s} {('never' if score == float('inf') else f'{score:5.2f}'):>7s}  "
              f"{(st['last_completed'] or '-')[:19]:20s} {str(st['last_rows'] or '-'):>9s}  "
              f"{len(st['bands']) - 1:5d}  {prog}")
    return 0


def cmd_sql(s: Settings, args) -> int:
    from .db import connect
    con = connect(s.data_dir)
    rel = con.sql(args.query)
    if rel is None:
        return 0
    if args.csv:
        rel.to_df().to_csv(sys.stdout, index=False) if _has_pandas() else print(rel.fetchall())
    else:
        rel.show(max_rows=args.limit, max_width=200)
    return 0


def cmd_dq(s: Settings, args) -> int:
    from .db import connect
    con = connect(s.data_dir)
    con.sql(f"""
        SELECT date_trunc('hour', ts) AS hour, severity, "check", sum(count) AS rows_affected,
               count(DISTINCT cycle_id) AS cycles, any_value(detail) AS example
        FROM dq WHERE ts >= now() - INTERVAL {int(args.hours)} HOUR
        GROUP BY ALL ORDER BY hour DESC, severity, "check"
    """).show(max_rows=200, max_width=200)
    con.sql(f"""
        SELECT status, count(*) AS cycles, sum(rows) AS rows, sum(offers_written) AS offers,
               sum(sweeps_completed) AS sweeps
        FROM cycles WHERE started_at >= now() - INTERVAL {int(args.hours)} HOUR GROUP BY status
    """).show()
    return 0


def cmd_pilot(s: Settings, args) -> int:
    from pathlib import Path
    from .profit import market
    from .profit.model import load_assumptions
    from .profit.pilot import build_pilot_report
    a = load_assumptions(Path(args.assumptions) if args.assumptions else None)
    m = market.load(s.data_dir, Path(args.phase1), args.days)
    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(args.report).write_text(build_pilot_report(a, m))
    print(f"wrote {args.report} (market data: {m.source})")
    return 0


def cmd_profit(s: Settings, args) -> int:
    from pathlib import Path
    from .profit import market as mk
    from .profit.model import breakeven, load_assumptions, make_build
    from .profit.report import build_report, measured_inputs, scenario_for, fmt_money, fmt_pct
    from .profit.model import simulate
    a = load_assumptions(Path(args.assumptions) if args.assumptions else None)
    phase1 = Path(args.phase1)
    m = mk.load(s.data_dir, phase1, days=args.days)
    if args.report:
        text = build_report(a, m)
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(text)
        print(f"wrote {args.report} (market data: {m.source})")
        return 0
    over = {}
    if args.fee is not None:
        over["marketplace_fee"] = args.fee
    if args.price is not None:
        over["price_per_gpu_hour"] = args.price
    sc = scenario_for(a, m, args.family, args.location, args.gpus, utilization=args.utilization, **over)
    if sc is None or not make_build(a, args.family, args.gpus, args.location).feasible:
        print("no data or infeasible build")
        return 1
    r = simulate(sc)
    be = breakeven(sc, "utilization", 0.0, 1.0)
    print(f"{args.family} x{args.gpus} in {args.location}: price ${sc.price_per_gpu_hour:.3f}/GPU-h, "
          f"util {fmt_pct(sc.utilization)}, fee {fmt_pct(sc.marketplace_fee)}")
    print(f"CAPEX {fmt_money(sc.build.capex)} | month 1: host revenue {fmt_money(r.month1['host_revenue'])}, "
          f"electricity {fmt_money(r.month1['electricity'])}, EBITDA {fmt_money(r.month1['ebitda'])}")
    print(f"IRR after tax {fmt_pct(r.irr_annual)} (pre-tax {fmt_pct(r.irr_pretax_annual)}), NPV {fmt_money(r.npv)}, "
          f"ROI {fmt_pct(r.roi)}, payback {r.payback_months or '> horizon'} months, "
          f"break-even utilization {'> 100%' if be is None else fmt_pct(be)}")
    return 0


def _has_pandas() -> bool:
    try:
        import pandas  # noqa: F401
        return True
    except ImportError:
        return False


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="gpumi", description="Vast.ai GPU market collector (read-only)")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect-once", help="run one budgeted collection cycle")
    c.add_argument("--max-rows", type=int, default=None, help="spend at most this many rows")
    sub.add_parser("run", help="collect continuously every GPUMI_INTERVAL_SECONDS (default 900)")
    sub.add_parser("status", help="row budget and slice freshness")
    q = sub.add_parser("sql", help="run a DuckDB query over the datasets")
    q.add_argument("query")
    q.add_argument("--csv", action="store_true")
    q.add_argument("--limit", type=int, default=50)
    d = sub.add_parser("dq", help="data quality summary")
    d.add_argument("--hours", type=int, default=24)
    pl = sub.add_parser("pilot", help="1-2 GPU pilot report: reverse payback, 1 vs 2 GPUs, sensitivities")
    pl.add_argument("--assumptions", default=None)
    pl.add_argument("--phase1", default="data/phase1/phase1_observations_20261218.json.gz")
    pl.add_argument("--days", type=int, default=7)
    pl.add_argument("--report", default="docs/phase3_pilot_viability.md")

    pr = sub.add_parser("profit", help="profitability model (one scenario, or --report for the full grid)")
    pr.add_argument("--family", default="RTX 5090")
    pr.add_argument("--gpus", type=int, default=8)
    pr.add_argument("--location", choices=["texas", "mexico"], default="texas")
    pr.add_argument("--utilization", type=float, default=None)
    pr.add_argument("--fee", type=float, default=None, help="marketplace fee override, e.g. 0.25")
    pr.add_argument("--price", type=float, default=None, help="price per GPU-hour override (USD)")
    pr.add_argument("--assumptions", default=None, help="path to an assumptions TOML")
    pr.add_argument("--phase1", default="data/phase1/phase1_observations_20261218.json.gz")
    pr.add_argument("--days", type=int, default=7, help="collector data window")
    pr.add_argument("--report", default=None, help="write the full Markdown report to this path")
    args = p.parse_args(argv)

    s = Settings.from_env()
    setup_logging(s.log_level)
    handlers = {"collect-once": cmd_collect_once, "run": cmd_run, "status": cmd_status,
                "sql": cmd_sql, "dq": cmd_dq, "profit": cmd_profit, "pilot": cmd_pilot}
    return handlers[args.cmd](s, args)


if __name__ == "__main__":
    sys.exit(main())
