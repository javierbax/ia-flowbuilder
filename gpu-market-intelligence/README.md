# gpu-market-intelligence

Read-only analysis of the Vast.ai GPU rental market, and of the economics of running GPU hardware.

| Phase | Status |
|---|---|
| 1. API discovery | done: `docs/phase1_api_discovery.md`, `docs/phase1_baseline_summary.md` |
| 2. Data collection | **collector built and tested offline**; first live cycles pending (quota reset) |
| 3. Analytics | **profitability model built** (`gpumi profit`, `gpumi pilot`, `docs/phase3_*`); market analytics pending |
| 4. Deployment (Docker, VPS) | not started |

## What it collects, and what it can't

- Source: `POST /api/v0/bundles/` (offer search). Read-only; it rents nothing and costs nothing.
  A key scoped to `misc` is enough.
- **Budget:** Vast.ai allows **20,000 search rows per UTC day**. The collector runs every 15 minutes,
  spends about 150–180 rows per cycle (spread evenly over what is left of the day, keeping 10% in
  reserve), and stops until 00:00 UTC if the quota is reported exhausted.
- **Coverage:** high-end models (H100, H200, B200, L40S, RTX PRO 6000, A100) are refreshed about every
  3 h; the large consumer pools (RTX 3090, 4090, 5090) about every 12 h. A full census every
  15 minutes does not fit in the quota.
- **States:** `available` (rentable=true), `unavailable` (rentable=false: rented, reserved or
  blocked; the API does not say which) and `unknown` (seen in one completed sweep, absent in
  the next). Nothing is ever labelled a confirmed rental. Confirmed rental metrics need a
  host account (`machine_read`).
- Search results are server-sampled when large, so every query is kept small (learned price
  bands). Counts are still lower bounds.

## How it works

- **slice** = one GPU model × available/unavailable.
- **band** = a price range inside a slice. A band that returns a full page is split; sparse
  neighbours are merged.
- **sweep** = every band of a slice. It may span several cycles. Disappearances are only judged
  between two completed sweeps.

## Usage

```bash
python -m venv .venv && .venv/bin/pip install -e '.[dev]'
cp .env.example .env            # set VAST_API_KEY (or rely on a proxy that injects it)
set -a; . ./.env; set +a

gpumi collect-once               # one budgeted cycle
gpumi collect-once --max-rows 40 # spend at most 40 rows
gpumi run                        # continuous, every 15 min, aligned to :00/:15/:30/:45
gpumi status                     # rows used today, slice freshness, sweeps in progress
gpumi dq --hours 24              # data quality summary
gpumi sql "SELECT gpu_family, availability_state, count(*) FROM offers GROUP BY ALL"
gpumi profit --family H200 --gpus 8 --location mexico --utilization 0.7
gpumi profit --report docs/phase3_profitability_initial.md   # full grid + sensitivities
gpumi pilot                     # 1-2 GPU pilots: reverse payback (max GPU price for 18/24/36 mo), sensitivities
.venv/bin/python -m pytest       # offline tests (fake API, model math)
```

## Profitability model

`src/gpumi/profit/assumptions.toml` holds every assumption (hardware prices, electricity for
Texas and Mexico, Vast.ai fee, utilization, price decline, taxes, resale), each with its source,
date and confidence. Measured inputs (listing price per GPU-hour by model and offer size, GPU
power limits) come from the collector, or from the Phase 1 snapshot. The model produces monthly
cash flows for one node and reports CAPEX, revenue, electricity, EBITDA, depreciation, taxes,
resale, NPV, IRR, ROI, payback and break-even utilization. Outputs label every figure [M]
measured, [A] assumption or [E] estimate.

## Data layout (`GPUMI_DATA_DIR`, all timestamps UTC)

```
raw/date=YYYY-MM-DD/cycle_<id>.jsonl.gz          one line per API call: request, metadata, offers (host IP removed)
parquet/offers/date=YYYY-MM-DD/cycle_<id>.parquet normalized offers (schema: src/gpumi/normalize.py)
parquet/band_runs|sweeps|dq|cycles/...           collector bookkeeping and data quality results
state/collector_state.json                       row ledger, learned bands, sweeps in progress
```

DuckDB views (`gpumi sql`): `offers` (deduplicated), `offers_raw`, `band_runs`, `sweeps`, `dq`,
`cycles`, `sweep_machines`, `machine_transitions` (`seen` / `appeared` / `unknown`).

Credentials come only from the environment. They are never logged (the JSON logger redacts the
key and any Bearer token) and never written to data files.
