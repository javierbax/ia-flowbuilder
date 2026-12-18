"""Raw JSON (gzip JSON lines) and partitioned Parquet writers. All timestamps are UTC."""
from __future__ import annotations

import gzip
import json
import os
from datetime import datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from .normalize import SCHEMA

_TYPES = {
    "string": pa.string(), "float64": pa.float64(), "int64": pa.int64(), "bool": pa.bool_(),
    "timestamp": pa.timestamp("us", tz="UTC"), "list<int64>": pa.list_(pa.int64()),
}
OFFERS_SCHEMA = pa.schema([(c, _TYPES[t]) for c, t in SCHEMA])

BAND_RUNS_SCHEMA = pa.schema([
    ("cycle_id", pa.string()), ("ts", pa.timestamp("us", tz="UTC")), ("slice_key", pa.string()),
    ("sweep_id", pa.string()), ("gpu_name", pa.string()), ("rentable", pa.bool_()),
    ("band_lo", pa.float64()), ("band_hi", pa.float64()), ("rows", pa.int64()), ("saturated", pa.bool_()),
    ("action", pa.string()), ("attempts", pa.int64()), ("elapsed_s", pa.float64()),
])
SWEEPS_SCHEMA = pa.schema([
    ("sweep_id", pa.string()), ("slice_key", pa.string()), ("gpu_name", pa.string()), ("rentable", pa.bool_()),
    ("started_at", pa.timestamp("us", tz="UTC")), ("completed_at", pa.timestamp("us", tz="UTC")),
    ("rows", pa.int64()), ("bands", pa.int64()), ("saturated_bands", pa.int64()),
    ("unsplittable_bands", pa.int64()),
])
DQ_SCHEMA = pa.schema([
    ("cycle_id", pa.string()), ("ts", pa.timestamp("us", tz="UTC")), ("scope", pa.string()),
    ("check", pa.string()), ("severity", pa.string()), ("count", pa.int64()), ("detail", pa.string()),
])
CYCLES_SCHEMA = pa.schema([
    ("cycle_id", pa.string()), ("started_at", pa.timestamp("us", tz="UTC")),
    ("finished_at", pa.timestamp("us", tz="UTC")), ("allowance_rows", pa.int64()), ("rows", pa.int64()),
    ("calls", pa.int64()), ("offers_written", pa.int64()), ("sweeps_completed", pa.int64()),
    ("status", pa.string()), ("message", pa.string()), ("auth_mode", pa.string()),
])
TABLES = {"offers": OFFERS_SCHEMA, "band_runs": BAND_RUNS_SCHEMA, "sweeps": SWEEPS_SCHEMA,
          "dq": DQ_SCHEMA, "cycles": CYCLES_SCHEMA}


class Storage:
    def __init__(self, data_dir: Path):
        self.root = Path(data_dir)

    def raw_writer(self, cycle_id: str, ts: datetime) -> "RawWriter":
        return RawWriter(self.root / "raw" / f"date={ts:%Y-%m-%d}" / f"cycle_{cycle_id}.jsonl.gz")

    def write_table(self, table: str, rows: list[dict], cycle_id: str, ts: datetime) -> Path | None:
        if not rows:
            return None
        schema = TABLES[table]
        arrow = pa.Table.from_pylist(rows, schema=schema)
        out = self.root / "parquet" / table / f"date={ts:%Y-%m-%d}" / f"cycle_{cycle_id}.parquet"
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".parquet.tmp")
        pq.write_table(arrow, tmp, compression="zstd")
        os.replace(tmp, out)  # readers never see a half-written file
        return out


class RawWriter:
    """One gzip JSON line per API call: request, response metadata and offers as returned
    (minus redacted fields). Lines are flushed as they are written, so a crash keeps them."""

    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        self._fh = gzip.open(path, "at")

    def write(self, record: dict) -> None:
        self._fh.write(json.dumps(record, default=str) + "\n")
        self._fh.flush()

    def close(self) -> None:
        self._fh.close()
