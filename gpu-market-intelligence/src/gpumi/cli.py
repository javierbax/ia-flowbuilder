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
    args = p.parse_args(argv)

    s = Settings.from_env()
    setup_logging(s.log_level)
    handlers = {"collect-once": cmd_collect_once, "run": cmd_run, "status": cmd_status,
                "sql": cmd_sql, "dq": cmd_dq}
    return handlers[args.cmd](s, args)


if __name__ == "__main__":
    sys.exit(main())
