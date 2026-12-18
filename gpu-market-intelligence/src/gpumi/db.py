"""DuckDB views over the Parquet datasets.

Views
  offers_raw        every stored offer row (may contain the same offer twice within a sweep
                    if a sweep spanned cycles and the price moved bands)
  offers            one row per (sweep_id, offer_id), latest observation
  band_runs, sweeps, dq, cycles
  sweep_machines    one row per (completed sweep, machine): what that sweep saw
  machine_transitions
                    consecutive completed sweeps of the same slice, per machine:
                    'seen'         - present in both
                    'appeared'     - absent before, present now
                    'unknown'      - present before, NOT observed now. This is never called a
                                     rental: it may be rented, unlisted, offline or missed
                                     by server-side sampling.
"""
from __future__ import annotations

from pathlib import Path

import duckdb

TABLES = ("offers", "band_runs", "sweeps", "dq", "cycles")


def connect(data_dir: Path, database: str = ":memory:") -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(database)
    con.execute("SET TimeZone='UTC'")
    root = Path(data_dir) / "parquet"
    for t in TABLES:
        files = list((root / t).glob("date=*/*.parquet"))
        name = "offers_raw" if t == "offers" else t
        if files:
            glob = (root / t / "date=*" / "*.parquet").as_posix()
            con.execute(f"CREATE OR REPLACE VIEW {name} AS "
                        f"SELECT * FROM read_parquet('{glob}', hive_partitioning=true, union_by_name=true)")
        else:
            _empty_view(con, t, name)
    con.execute("""
        CREATE OR REPLACE VIEW offers AS
        SELECT * EXCLUDE (rn) FROM (
          SELECT *, row_number() OVER (PARTITION BY sweep_id, offer_id ORDER BY observed_at DESC) AS rn
          FROM offers_raw) WHERE rn = 1
    """)
    con.execute("""
        CREATE OR REPLACE VIEW sweep_machines AS
        SELECT s.sweep_id, s.slice_key, s.gpu_name, s.rentable, s.completed_at,
               o.machine_id,
               any_value(o.host_id) AS host_id,
               max(o.machine_total_gpus) AS machine_total_gpus,
               count(DISTINCT o.offer_id) AS offers,
               count(DISTINCT g.gpu_id) AS gpus_in_offers,
               min(o.price_per_gpu_hour) AS min_price_per_gpu_hour,
               any_value(o.country_code) AS country_code,
               any_value(o.verification) AS verification
        FROM sweeps s
        JOIN offers o USING (sweep_id)
        LEFT JOIN (SELECT sweep_id, offer_id, unnest(gpu_ids) AS gpu_id FROM offers) g
               ON g.sweep_id = o.sweep_id AND g.offer_id = o.offer_id
        GROUP BY ALL
    """)
    con.execute("""
        CREATE OR REPLACE VIEW sweep_pairs AS
        SELECT slice_key, sweep_id, completed_at,
               lag(sweep_id) OVER (PARTITION BY slice_key ORDER BY completed_at) AS prev_sweep_id,
               lag(completed_at) OVER (PARTITION BY slice_key ORDER BY completed_at) AS prev_completed_at
        FROM sweeps
    """)
    con.execute("""
        CREATE OR REPLACE VIEW machine_transitions AS
        WITH p AS (SELECT * FROM sweep_pairs WHERE prev_sweep_id IS NOT NULL),
        prev_m AS (SELECT p.sweep_id AS cur_sweep, sm.machine_id
                   FROM p JOIN sweep_machines sm ON sm.sweep_id = p.prev_sweep_id),
        cur_m AS (SELECT p.sweep_id AS cur_sweep, sm.machine_id
                  FROM p JOIN sweep_machines sm ON sm.sweep_id = p.sweep_id),
        u AS (SELECT coalesce(a.cur_sweep, b.cur_sweep) AS cur_sweep,
                     coalesce(a.machine_id, b.machine_id) AS machine_id,
                     a.machine_id IS NOT NULL AS in_prev, b.machine_id IS NOT NULL AS in_cur
              FROM prev_m a FULL OUTER JOIN cur_m b
                ON a.cur_sweep = b.cur_sweep AND a.machine_id = b.machine_id)
        SELECT p.slice_key, p.prev_sweep_id, p.sweep_id, p.prev_completed_at, p.completed_at, u.machine_id,
               CASE WHEN u.in_prev AND u.in_cur THEN 'seen'
                    WHEN u.in_cur THEN 'appeared'
                    ELSE 'unknown' END AS transition
        FROM u JOIN p ON p.sweep_id = u.cur_sweep
    """)
    return con


def _empty_view(con, table: str, name: str) -> None:
    from .storage import TABLES as SCHEMAS
    import pyarrow as pa
    empty = pa.Table.from_pylist([], schema=SCHEMAS[table])
    con.register(f"_empty_{table}", empty)
    con.execute(f"CREATE OR REPLACE VIEW {name} AS SELECT * FROM _empty_{table}")
