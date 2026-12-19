# Host requirements, market-metrics access and host commission (researched 2026-12-19)

This research supports the pilot decision. Each statement is labelled **[V]** when we verified it ourselves against the live API, **[D]** when official Vast.ai documentation states it, and **[S]** when only a secondary or third-party source says it. Unverified items are flagged as such.

## 1. Becoming a host: minimum requirements and registration

**Registration [D]** ([hosting overview](https://docs.vast.ai/host/hosting-overview.md), [verification stages](https://docs.vast.ai/host/verification-stages.md), [self-test](https://docs.vast.ai/host/how-to-self-test.md)):

1. Create a separate host account. Client and host roles on one account are not supported.
2. Accept the hosting agreement at cloud.vast.ai/host/setup, which converts the account to a host account.
3. Install Ubuntu Server, the NVIDIA driver and the Vast daemon. Open the required port range.
4. List the machine with a price, a minimum bid and an end date.
5. Run the self-test.
6. Verification is automatic; there is no manual review. Vast provides no setup support.

**Minimums for verification [D]** (from verification-stages, read 2026-12-19). A machine can list while unverified, but renters filter by verification, so for practical purposes these are the requirements:

| Area | Minimum |
|---|---|
| GPU | More than 7 GB VRAM per GPU. CUDA 11.8 or newer (12.6 or newer on ARM64). PCIe bandwidth above 2.85 GiB/s per GPU. |
| CPU | x86_64 or ARM64, 2 physical cores per GPU |
| System RAM | **At least 0.95 × total GPU VRAM** (for example, 2× RTX PRO 6000 needs ≥ 183 GB) |
| Storage | SSD, with a dedicated 200 GB drive for Docker and 20 GB free on root |
| Network | 500 Mbps down and 500 Mbps up, wired. A **public IPv4 address** is required (CGNAT or a shared ISP IP cannot host). 5 forwarded ports per GPU, 100 recommended. |
| OS | Ubuntu Server 22.04 LTS or 24.04 LTS (no desktop editions), patched kernel, supported NVIDIA driver, SSH key-only login with one key per machine, Secure Boot off |
| Reliability | Score above 90%. A stable machine typically reaches this "within a few days". Clients expect close to 100% uptime during a rental. |

Meeting the minimums makes a machine *eligible* for verification; it does not guarantee it [D].

What this means for the model: the RAM rule drives platform cost for large-VRAM cards, and DDR5 prices are at an all-time high in December 2026. The rule is now built into the pilot platform cost (`[pilot]` in assumptions.toml). Symmetric 500/500 Mbps service with a public IPv4 address is often not part of a residential plan. If your existing line does not meet it, the "dedicated internet line" sensitivity applies, and it removes most of the margin for small pilots.

## 2. Market metrics (machine_read): global data or own machine only?

- **[V]** On 2026-12-19, with the current client key, `GET /api/v0/metrics/gpu/current/`, `/history/` and `/locations/` all return `401 "Your key lacks the machine_read permission group"`. Earlier, the client account was refused when it tried to create a key that includes `machine_read`.
- **[D]** The [GPU Market Metrics](https://docs.vast.ai/host/market-metrics.md) page describes the data as marketplace-wide: "real-time and historical data on GPU supply, demand, pricing, and geographic distribution across the marketplace". It states: "All three [dashboards, CLI, REST API] require a **host API key**. Regular client keys will receive a `401` error."
- **[D]** The history endpoint ([show-gpu-trends](https://docs.vast.ai/api-reference/machines/show-gpu-trends)) returns these fields per time point: `rented_verified`, `avail_verified`, `rented_unverified`, `avail_unverified`, `total`, plus `rented_p10/median/p90` and `avail_p10/median/p90` prices. Custom `start`, `end` and `step` are supported. The current snapshot also has `usage` and `usage_30d`. Rented counts over total counts would be the marketplace utilization proxy this project lacks.
- **[D]** The per-machine dashboard ([Machine Metrics](https://docs.vast.ai/host/machine-metrics.md)) is a separate feature. It covers your own machines' CPU, GPU, disk and network history.
- **[D]** (official source code, not prose docs) The SDK/CLI v1.15.1 says the market metrics are "available to admins and hosts". It handles a `needs_machine` response for hosts with **no active machine**. This suggests registration alone is not enough and at least one active machine may be required.

**Conclusion.** The documentation says a host key gives *global* supply, demand, rented-count and price history, not only data for your own machine. **We have not verified this.** We cannot test it without a host account. It is also unconfirmed whether:

- a host account with no active machine gets the data (the SDK suggests it does not);
- how much history is retained (not documented);
- `rented_*` counts mean confirmed rentals or "not available" (undefined in the docs).

The cheapest way to verify is to register a host account, add one machine, and call the three endpoints. Until then, treat global utilization data as unavailable.

## 3. Marketplace commission charged to hosts

| Source | Statement | Date |
|---|---|---|
| [Vast FAQ](https://cdn.vast.ai/faq/) [D] | Hosts keep 75%, Vast keeps 25% | undated (not reachable from this environment; read via search snippet) |
| [June 2024 product update](https://vast.ai/article/june-2024-product-update) [D] | Host fee removed and replaced by an "internal surcharge model". Hosts earn the price they set and renters are unaffected. Surcharge rate not disclosed. | 2024-06-30 |
| [2024 round-up](https://vast.ai/article/vast-ai-highlights-2024-round-up) [D] | Repeats that hosting fees were eliminated in June 2024 | 2025-01 |
| docs.vast.ai host pages (payment, earning, optimization guide) [D] | No percentage stated. Payouts are weekly, and the first payout arrives in up to about 2 weeks. | read 2026-12-19 |
| Third-party guides [S] | Anywhere from 0% to 30% ([Paralon](https://paraloncloud.com/resources/paralon-vs-vast-ai-for-hosts) says Vast does not publish a rate) | 2026 |
| Listing JSON [V] | `dph_base` equals `search.gpuCostPerHour`. There is no fee or surcharge field, so the API does not reveal the split. | 2026-12-19 |

**Conclusion.** The most recent official statement is that the host keeps the price it sets. What matters for the model is a different question: what share of the **observed listing price** reaches the host. That depends on whether listed prices include the undisclosed surcharge, and we cannot measure that from outside. The model therefore keeps **25%** as a conservative bound and reports 0%, 10% and 15% as sensitivities. One host-side test would settle it: list a machine at a known price and compare it with the price renters see in search.

## 4. Hardware price revalidation (2026-12-19)

The values used are in `src/gpumi/profit/assumptions.toml`, with URLs.

| GPU | Used, sold data | Used, asking prices | New retail | Base used in model |
|---|---|---|---|---|
| RTX 3090 | $1,608–1,650 median; 1,000+ eBay sales in 90 days (several trackers) | ~$1,500+ | – | $1,625 |
| RTX 4090 | $3,247 median (264 sales); $2,706 in Nov (98 sales) | $3,100–3,600 | – | $3,250 |
| RTX 5090 | not found | $4,799–5,009 | $6,499–7,485 (MSRP $1,999 not available) | $5,000 (low confidence) |
| RTX PRO 6000 Blackwell | $15,000–16,500 (Max-Q $14,500–15,000) | from $17,000; refurbished $19,300–20,000 | $17,999.99 (Amazon) | $15,750 (low confidence) |
| L40S | not found | $7,300–10,349 | refurbished $12,799 | $8,500 (low confidence) |
| A100 80GB PCIe | ~$15,500 median (only 7 sales) | $15,950–17,499 | refurbished $22,500 | $15,500 (low confidence) |
| HGX H100 8-GPU | – | used $150k–250k (valuation firms) | $250k–320k | unchanged ($285k new / $195k used) |

Wholesale distributors (for example Ingram, TD Synnex, Arrow, or NVIDIA partners for the RTX PRO and L40S) publish no list prices. They sell on quote only, so no wholesale figure can be verified from public data. Trend: used-card prices rose from September to December 2026, alongside the DRAM shortage.
