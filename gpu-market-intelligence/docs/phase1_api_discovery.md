# Phase 1 — Vast.ai API discovery

Date of tests: 2026-12-18 (UTC). Every result below comes from real HTTP calls made
that day, unless a line is marked **(docs)** (official documentation) or **(code)**
(CLI/SDK source). Only read-only calls were made: offer searches and metrics GETs.
No instance was created and nothing was charged.

## Sources reviewed

| Source | Version | Notes |
|---|---|---|
| `vast-ai/vast-cli` `vast.py` (GitHub master) | 9,368 lines | Legacy single-file CLI. Has no metrics commands. |
| `vastai` / `vastai-sdk` wheels on PyPI | 1.15.1 | Current CLI/SDK package (`vastai/api/*.py`). Adds `metrics.py`. |
| docs.vast.ai (`llms.txt`, CLI reference, API rate-limit page) | as served 2026-12-18 | |

## Authentication

* Header: `Authorization: Bearer <key>` **(code: `apiheaders`)**. The key is read from the
  `VAST_API_KEY` environment variable, or injected by an HTTPS proxy. It is never logged.
* `POST /api/v0/bundles/` (offer search) **works without authentication** (tested).
* Authentication changes offer search behaviour: without a key, `limit` is ignored and
  responses are capped at **64 rows**. With a key, `limit` is honoured (a 4090 query with
  `limit=500` returned 218 rows; a whole-market query with `limit=20000` returned 512).
  Even then the result is still a sample (see "Completeness").
* Metrics endpoints answered `403 auth_error "This action requires login."` without a key,
  and `401 "Your key lacks the machine_read permission group"` with the key provided
  for this project.

## Endpoints

| Endpoint | Method | Auth | Status for this project | What it gives |
|---|---|---|---|---|
| `/api/v0/bundles/` | POST (JSON query) | optional | **Working** | Live offers (asks), 100 fields each |
| `/api/v0/search/asks/` | PUT `{"q": {...}}` | optional | Working, same data | Same offers. Stricter rate limit (`x-ratelimit-limit: 10`). The SDK's `select_cols: ["*"]` is **rejected** (400); omit `select_cols`. |
| `/api/v0/metrics/gpu/current/` | GET | key with `machine_read` **and** an account with active hosted machines **(code: `needs_machine`)** | **Blocked** (401) | Per-GPU total / available / rented counts, usage %, price p10/median/p90 |
| `/api/v0/metrics/gpu/history/` | GET `gpu_name,start,end,step,num_gpus,verified,hosting_type` | same | **Blocked** (401) | Time series: rented vs available counts, **rented-price** and available-price percentiles |
| `/api/v0/metrics/gpu/locations/` | GET | same | **Blocked** (401) | GPU counts by city / country / state |
| `/api/v0/machines/...`, `/users/me/machine-earnings` | GET | owner only | Not applicable | Only the caller's own machines |

The `metrics/gpu/*` endpoints are the only official source of **confirmed** rented
counts and rented prices. To unlock them, the key needs the `machine_read` permission
group. The SDK also states they are for "hosts with active machines" **(code)**. If the
account hosts no machines, the response is expected to be `{"gpus": [], "needs_machine": true}`;
this is untested, because the current key fails before that check.

## Query language (`/bundles/`)

```json
{"gpu_name": {"eq": "RTX 4090"}, "num_gpus": {"eq": 8}, "rentable": {"eq": false},
 "verified": {"eq": "any"}, "external": {"eq": "any"}, "rented": {"eq": "any"},
 "dph_total": {"gte": 0.3, "lt": 0.6}, "order": [["dph_total", "asc"]],
 "type": "on-demand", "allocated_storage": 5.0}
```

* Operators: `eq, neq, lt, lte, gt, gte, in, notin`. Use `"any"` to disable a default filter.
* `type`: `on-demand`, `bid` (interruptible), `reserved`. All three tested OK.
* **There is no offset pagination.** `offset` gives 400 (`offset: Input should be a valid dictionary`).
* **Filtering on `id` is unreliable.** `id > X` returned 0 rows while larger ids existed.
  Use price bands (`dph_total`) as the keyset instead.
* `disable_bundling: true` changes nothing (tested). The SDK marks it as deprecated.
* `rented` is **not** a market-wide rental flag. The CLI docs describe it as "conflicts
  with *your own* stopped instances". It is `false` on every row returned.

## Rate limits

* Response headers on `/bundles/`: `x-ratelimit-limit: 30`, `x-ratelimit-remaining`,
  `x-ratelimit-reset` (epoch). `/search/asks/`: limit 10.
* About 1 request/s for several hundred calls produced no 429.
* **(docs)** Limits apply per endpoint and per identity (token + IP), as a minimum interval
  between calls. A 429 body is `API requests too frequent`. The docs say no `Retry-After`
  is sent, but the SDK honours one if present.
* **Daily search ROW quota: 20,000 rows per identity per UTC day (measured).** It was used up
  during these tests at about 18:13 UTC. Response:
  `HTTP 429 {"error":"search_quota_exceeded","msg":"Daily search row quota exhausted","retry_after":20774,"limit":20000,"remaining":0}`
  with headers `Retry-After`, `X-Ratelimit-Limit: 20000`, `X-Ratelimit-Remaining: 0`,
  `X-Ratelimit-Reset: <next 00:00 UTC>`. The quota counts **rows returned**, not requests.
  It is not retried. It is unknown whether unauthenticated calls from the same IP share this budget.

## Offer schema (100 fields; key ones)

| Need | Field(s) | Observed |
|---|---|---|
| GPU model | `gpu_name`, `gpu_arch`, `compute_cap` | e.g. `RTX 5090`, `nvidia`, `1200` |
| VRAM | `gpu_ram` (MB per GPU), `gpu_total_ram` | `32607` |
| GPU count | `num_gpus` (in this offer), `gpu_frac` (offer/machine) | machine total = `num_gpus / gpu_frac` (consistent on every machine checked) |
| Physical GPU identity | `gpu_ids` (list) | stable per physical GPU; use for supply dedup |
| Price | `dph_total` (GPU + storage, $/h), `dph_base`, `min_bid`, `storage_cost`, `inet_up_cost`, `inet_down_cost`, `vram_costperhour` | |
| Geography | `geolocation` ("China, CN"), `geolocode` | free text "Region, CC" |
| Machine / host / offer | `machine_id`, `host_id`, `id` = `ask_contract_id`, `bundle_id` | |
| Availability | `rentable` (bool), `start_date`, `end_date`, `duration` | non-rentable offers have `start_date=null` |
| Reliability | `reliability`, `reliability2`, `reliability_mult`, `verification` (`verified`/`unverified`/`deverified`) | |
| PCIe | `pci_gen`, `pcie_bw` (GB/s), `gpu_lanes` | |
| Internet | `inet_up`, `inet_down` (Mb/s), `static_ip`, `direct_port_count` | |
| Hosting type | `hosting_type` (0/1), `datacenter` filter | |
| Performance | `dlperf`, `total_flops`, `dlperf_per_dphtotal`, `flops_per_dphtotal` | |

`public_ipaddr` (the host's IP address) is present. It is redacted from stored data.

## Availability states — what can and cannot be measured

* `rentable=true` → the offer could be rented right now: **available**.
* `rentable=false` → offer is listed but cannot be rented now. Machines show up with both
  states at once (for example 5 of 8 H100 SXM machines had both), which is consistent with
  partly rented machines. **But the API does not say why** an offer is not rentable: it
  could be rented, reserved, or blocked by the host. In the dataset it is stored as
  **`unavailable`**, never as `rented`.
* An offer **disappearing** is stored as **`unknown`** (unlisted, rented, offline, or
  missed by sampling — see next section).
* **Confirmed rented** counts exist only in `metrics/gpu/*`, which is blocked for this key.

## Completeness — the most important limitation

Offer search returns a **server-selected subset** whenever the matching set is large:

| Test (RTX 4090, rentable) | Machines found | Overlap between 2 runs |
|---|---|---|
| Single unauthenticated query | 50 (64-row cap) | — |
| Single authenticated query, `limit=5000` | 149 / 153 | 121 |
| Price-band slicer, split when ≥64 rows | 267 / 267 | 208 |
| Price-band slicer, split when ≥24 rows | 409 / 405 | 353 (union of all runs: 477) |

Small slices look complete: H100 SXM returned the same 8 machines in 3 of 3 runs. Larger
slices are not, and finer slicing finds more machines. Implications for Phase 2:

1. The collector must slice finely (model × GPU count × rentable × price band) and
   union results by `machine_id` / `gpu_ids`.
2. Supply counts are **lower bounds**. The total can be **estimated** from two
   independent passes with capture–recapture: Lincoln–Petersen gives 409×405/353 ≈ 469
   RTX 4090 rentable machines. Any figure produced this way is labelled an estimate.
3. Request budget per full pass is set by the slicing depth. The daily search quota is
   unknown, so the 15-minute schedule must be adaptive (see recommendations).

## Baseline dataset

`data/phase1/phase1_observations_20261218.json.gz` holds every offer row returned by the probes
(5,147 observations, 3,129 offer ids, 1,746 machines, 17:47–18:12 UTC, `public_ipaddr`
removed). The summary is in `docs/phase1_baseline_summary.md`. A planned balanced snapshot
(`scripts/phase1_baseline.py`) was cut short when the daily quota ran out. It can run after
00:00 UTC, but a full run needs more rows than one day's quota, so in Phase 2 it becomes
the budgeted collector.

## Recommendations / decisions needed

1. **API key permissions.** Create a read-only key that includes `machine_read`. If the
   account hosts no machines, the metrics endpoints may still answer `needs_machine`, and
   the project then relies on offer snapshots only.
2. **Collector budget (hard constraint).** 20,000 rows/day ÷ 96 fifteen-minute cycles ≈ **208
   rows per cycle**, while a single fine-sliced pass over the RTX 4090 alone returned about
   800 rows. A full census every 15 minutes is **not possible** with one key. Proposed
   design: a row-budgeted scheduler. Each 15-minute cycle spends a fixed share (e.g. 150 rows)
   on a rotating set of slices: small, high-value slices (H100/H200/B200/L40S/PRO 6000) often,
   and large consumer slices (3090/4090/5090) at lower frequency. A fuller sweep runs once or
   twice a day with the remaining budget. The collector tracks rows used from `X-Ratelimit-*`
   headers and stops for the day on `search_quota_exceeded`.
3. **Utilization.** Report it as "share of observed GPUs whose offers are not rentable"
   (an *observed unavailability ratio*), not as a rented share, unless metrics access is granted.
