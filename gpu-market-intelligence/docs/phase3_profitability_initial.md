# GPU hosting profitability on Vast.ai — model run 2026-12-18 22:46 UTC

Labels: **[M]** measured from Vast.ai listings · **[A]** assumption (sourced or author estimate, see register below) · **[E]** model estimate from [M] and [A].

Market data [M]: Phase 1 snapshot phase1_observations_20261218.json.gz (3129 offers), 2026-12-18 17:47 – 2026-12-18 18:11 UTC. Prices are **listed** prices (all listings), not confirmed transaction prices. Occupancy is **not measured**; it is an assumption.

## 1. Base case: one node per model, configuration and location

Utilization 60% [A] · marketplace fee 25% [A] · rental price decline 15%/yr [A] · horizon 3 years · resale 35% of CAPEX [A].

| Model | GPUs | Location | Price $/GPU-h [M] | CAPEX [A] | Host revenue/mo [E] | Electricity/mo [E] | EBITDA/mo [E] | Payback [E] | IRR after tax [E] | NPV @12% [E] | ROI [E] | Break-even utilization [E] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RTX 3090 | 1 | Texas | 0.174 (n=134) | $3,000 | $57 | $27 | -$129 | > horizon | -84% | -$6,518 | -234% | > 100% |
| RTX 3090 | 1 | Nuevo Leon | 0.174 (n=134) | $3,150 | $57 | $31 | -$104 | > horizon | -76% | -$5,868 | -198% | > 100% |
| RTX 3090 | 2 | Texas | 0.214 (n=31) | $5,500 | $141 | $50 | -$78 | > horizon | -59% | -$7,307 | -134% | > 100% |
| RTX 3090 | 2 | Nuevo Leon | 0.214 (n=31) | $5,775 | $141 | $58 | -$57 | > horizon | -53% | -$6,881 | -118% | > 100% |
| RTX 3090 | 4 | Texas | 0.214 (n=18) | $12,000 | $281 | $100 | -$9 | > horizon | -39% | -$10,923 | -85% | > 100% |
| RTX 3090 | 4 | Nuevo Leon | 0.214 (n=18) | $12,600 | $281 | $116 | $2 | > horizon | -37% | -$11,026 | -81% | > 100% |
| RTX 3090 | 8 | Texas | 0.184 (n=8) | $26,000 | $483 | $200 | $46 | > horizon | -34% | -$20,941 | -72% | > 100% |
| RTX 3090 | 8 | Nuevo Leon | 0.184 (n=8) | $27,300 | $483 | $233 | $39 | > horizon | -34% | -$22,143 | -73% | > 100% |
| RTX 4090 | 1 | Texas | 0.441 (n=734) | $4,500 | $145 | $31 | -$51 | > horizon | -57% | -$5,787 | -130% | > 100% |
| RTX 4090 | 1 | Nuevo Leon | 0.441 (n=734) | $4,725 | $145 | $37 | -$27 | > horizon | -49% | -$5,225 | -108% | > 100% |
| RTX 4090 | 2 | Texas | 0.454 (n=257) | $8,500 | $298 | $59 | $60 | > horizon | -31% | -$6,287 | -65% | > 100% |
| RTX 4090 | 2 | Nuevo Leon | 0.454 (n=257) | $8,925 | $298 | $69 | $79 | > horizon | -28% | -$6,037 | -57% | > 100% |
| RTX 4090 | 4 | Texas | 0.455 (n=98) | $18,000 | $597 | $119 | $269 | > horizon | -18% | -$8,844 | -36% | > 100% |
| RTX 4090 | 4 | Nuevo Leon | 0.455 (n=98) | $18,900 | $597 | $138 | $276 | > horizon | -18% | -$9,297 | -36% | > 100% |
| RTX 4090 | 8 | Texas | 0.460 (n=16) | $38,000 | $1,210 | $237 | $696 | > horizon | -11% | -$14,458 | -22% | 99% |
| RTX 4090 | 8 | Nuevo Leon | 0.460 (n=16) | $39,900 | $1,210 | $277 | $680 | > horizon | -13% | -$16,361 | -26% | > 100% |
| RTX 5090 | 1 | Texas | 0.588 (n=71) | $8,500 | $193 | $37 | -$22 | > horizon | -42% | -$8,189 | -91% | > 100% |
| RTX 5090 | 1 | Nuevo Leon | 0.588 (n=71) | $8,925 | $193 | $43 | $0 | > horizon | -37% | -$7,827 | -81% | > 100% |
| RTX 5090 | 2 | Texas | 0.601 (n=53) | $16,500 | $395 | $71 | $119 | > horizon | -27% | -$11,089 | -57% | > 100% |
| RTX 5090 | 2 | Nuevo Leon | 0.601 (n=53) | $17,325 | $395 | $83 | $134 | > horizon | -26% | -$11,238 | -54% | > 100% |
| RTX 5090 | 4 | Texas | 0.635 (n=28) | $34,000 | $834 | $142 | $428 | > horizon | -18% | -$17,385 | -38% | > 100% |
| RTX 5090 | 4 | Nuevo Leon | 0.635 (n=28) | $35,700 | $834 | $166 | $429 | > horizon | -19% | -$18,638 | -39% | > 100% |
| RTX 5090 | 8 | Texas | 0.600 (n=23) | $70,000 | $1,577 | $284 | $910 | > horizon | -17% | -$34,144 | -35% | > 100% |
| RTX 5090 | 8 | Nuevo Leon | 0.600 (n=23) | $73,500 | $1,577 | $332 | $881 | > horizon | -18% | -$37,647 | -38% | > 100% |
| RTX PRO 6000 | 1 | Texas | 1.448 (n=12) | $21,499 | $476 | $38 | $216 | > horizon | -22% | -$12,372 | -45% | > 100% |
| RTX PRO 6000 | 1 | Nuevo Leon | 1.448 (n=12) | $22,574 | $476 | $45 | $236 | > horizon | -21% | -$12,570 | -43% | > 100% |
| RTX PRO 6000 | 2 | Texas | 1.467 (n=8) | $42,498 | $964 | $73 | $599 | > horizon | -15% | -$19,349 | -31% | > 100% |
| RTX PRO 6000 | 2 | Nuevo Leon | 1.467 (n=8) | $44,623 | $964 | $86 | $610 | > horizon | -15% | -$20,618 | -32% | > 100% |
| RTX PRO 6000 | 4 | Texas | 1.567 (n=6) | $85,996 | $2,059 | $147 | $1,476 | > horizon | -10% | -$31,775 | -21% | > 100% |
| RTX PRO 6000 | 4 | Nuevo Leon | 1.567 (n=6) | $90,296 | $2,059 | $171 | $1,467 | > horizon | -11% | -$35,267 | -23% | > 100% |
| RTX PRO 6000 | 8 | Texas | 1.594 (n=6) | $173,992 | $4,188 | $294 | $3,164 | > horizon | -9% | -$58,982 | -17% | > 100% |
| RTX PRO 6000 | 8 | Nuevo Leon | 1.594 (n=6) | $182,692 | $4,188 | $342 | $3,117 | > horizon | -10% | -$66,962 | -20% | > 100% |
| L40S | 1 | Texas | 0.681 (n=20) | $8,800 | $224 | $27 | $18 | > horizon | -36% | -$7,374 | -76% | > 100% |
| L40S | 1 | Nuevo Leon | 0.681 (n=20) | $9,240 | $224 | $31 | $42 | > horizon | -31% | -$6,972 | -66% | > 100% |
| L40S | 2 | Texas | 0.734 (n=11) | $17,100 | $482 | $50 | $225 | > horizon | -19% | -$8,816 | -38% | > 100% |
| L40S | 2 | Nuevo Leon | 0.734 (n=11) | $17,955 | $482 | $58 | $244 | > horizon | -18% | -$8,885 | -36% | > 100% |
| L40S | 4 | Texas | 0.467 (n=10) | $35,200 | $614 | $100 | $246 | > horizon | -25% | -$22,533 | -53% | > 100% |
| L40S | 4 | Nuevo Leon | 0.467 (n=10) | $36,960 | $614 | $116 | $254 | > horizon | -25% | -$23,625 | -52% | > 100% |
| L40S | 8 | Texas | 0.467 (n=6) | $72,400 | $1,227 | $200 | $636 | > horizon | -22% | -$42,222 | -46% | > 100% |
| L40S | 8 | Nuevo Leon | 0.467 (n=6) | $76,020 | $1,227 | $233 | $620 | > horizon | -23% | -$45,401 | -47% | > 100% |
| A100 | 1 | Texas | 0.802 (n=33) | $17,200 | $263 | $24 | $32 | > horizon | -32% | -$13,489 | -70% | > 100% |
| A100 | 1 | Nuevo Leon | 0.802 (n=33) | $18,060 | $263 | $28 | $55 | > horizon | -30% | -$13,433 | -65% | > 100% |
| A100 | 2 | Texas | 0.801 (n=21) | $33,900 | $526 | $45 | $218 | > horizon | -25% | -$21,907 | -53% | > 100% |
| A100 | 2 | Nuevo Leon | 0.801 (n=21) | $35,595 | $526 | $53 | $235 | > horizon | -25% | -$22,668 | -52% | > 100% |
| A100 | 4 | Texas | 0.847 (n=8) | $68,800 | $1,113 | $91 | $643 | > horizon | -21% | -$38,619 | -43% | > 100% |
| A100 | 4 | Nuevo Leon | 0.847 (n=8) | $72,240 | $1,113 | $106 | $647 | > horizon | -21% | -$41,094 | -44% | > 100% |
| A100 | 8 | Texas | 0.800 (n=5) | $139,600 | $2,103 | $181 | $1,306 | > horizon | -20% | -$77,421 | -42% | > 100% |
| A100 | 8 | Nuevo Leon | 0.800 (n=5) | $146,580 | $2,103 | $211 | $1,283 | > horizon | -21% | -$83,368 | -44% | > 100% |
| H100 | 8 | Texas | 2.318* (n=34) | $285,000 | $6,091 | $571 | $4,420 | > horizon | -12% | -$115,303 | -25% | > 100% |
| H100 | 8 | Nuevo Leon | 2.318* (n=34) | $299,250 | $6,091 | $665 | $4,308 | > horizon | -14% | -$129,405 | -28% | > 100% |
| H200 | 8 | Texas | 4.507 (n=6) | $370,000 | $11,845 | $571 | $9,891 | 36 mo | 3% | -$50,875 | 6% | 73% |
| H200 | 8 | Nuevo Leon | 4.507 (n=6) | $388,500 | $11,845 | $665 | $9,765 | 36 mo | 1% | -$66,919 | 2% | 80% |
| B200 | 8 | Texas | 7.501 (n=14) | $450,000 | $19,712 | $752 | $17,311 | 34 mo | 19% | $44,902 | 33% | 53% |
| B200 | 8 | Nuevo Leon | 7.501 (n=14) | $472,500 | $19,712 | $876 | $17,141 | 36 mo | 14% | $11,418 | 25% | 58% |

`*` price from all offer sizes of that model (fewer than 3 listings of that exact size).
HGX models (H100, H200, B200) are only built as 8-GPU systems and priced with SXM listings.

- RTX 3090 ×8: 8 consumer cards need a special chassis (blower or riser build); availability not verified
- RTX 4090 ×8: 8 consumer cards need a special chassis (blower or riser build); availability not verified
- RTX 5090 ×8: 8 consumer cards need a special chassis (blower or riser build); availability not verified

## 2. Sensitivity: utilization [A] (after-tax IRR / NPV, Texas vs Mexico)

| Build | util 40% | util 60% | util 80% |
|---|---|---|---|
| RTX 4090 ×8 | TX -23% / -$22,695<br>MX -23% / -$24,322 | TX -11% / -$14,458<br>MX -13% / -$16,361 | TX 1% / -$6,387<br>MX -1% / -$8,406 |
| RTX 5090 ×8 | TX -25% / -$44,995<br>MX -26% / -$48,157 | TX -17% / -$34,144<br>MX -18% / -$37,647 | TX -8% / -$23,294<br>MX -10% / -$27,136 |
| RTX PRO 6000 ×8 | TX -19% / -$91,108<br>MX -19% / -$98,736 | TX -9% / -$58,982<br>MX -10% / -$66,962 | TX 2% / -$28,008<br>MX -0% / -$35,187 |
| H100 ×8 | TX -21% / -$161,769<br>MX -22% / -$175,317 | TX -12% / -$115,303<br>MX -14% / -$129,405 | TX -3% / -$68,836<br>MX -5% / -$83,493 |
| H200 ×8 | TX -11% / -$140,078<br>MX -12% / -$157,248 | TX 3% / -$50,875<br>MX 1% / -$66,919 | TX 17% / $26,315<br>MX 12% / $185 |
| B200 ×8 | TX 0% / -$84,369<br>MX -2% / -$105,154 | TX 19% / $44,902<br>MX 14% / $11,418 | TX 41% / $172,165<br>MX 30% / $120,672 |

## 3. Sensitivity: other key assumptions (Texas, base utilization, after-tax IRR)

| Build | Base | Fee 0% | Price −25% | No price decline | Price decline 30%/yr | Resale 15% | Resale 50% | Industrial power rate | 5-yr straight-line tax depreciation |
|---|---|---|---|---|---|---|---|---|---|
| RTX 4090 ×8 | -11% | 3% | -22% | 0% | -22% | -25% | -3% | -9% | -11% |
| RTX 5090 ×8 | -17% | -7% | -24% | -9% | -24% | -32% | -9% | -16% | -17% |
| RTX PRO 6000 ×8 | -9% | 2% | -17% | 0% | -16% | -22% | -1% | -8% | -9% |
| H100 ×8 | -12% | -2% | -19% | -4% | -19% | -26% | -4% | -12% | -12% |
| H200 ×8 | 3% | 17% | -8% | 13% | -6% | -7% | 9% | 4% | 3% |
| B200 ×8 | 19% | 42% | 4% | 33% | 6% | 11% | 24% | 20% | 17% |

## 4. Measured listing prices by offer size [M] ($/GPU-hour, median, n listings)

Available = could be rented at observation time; unavailable = listed but not rentable (rented, reserved or blocked; cause not exposed).

| Model (API names) | Basis | 1 GPU | 2 GPU | 4 GPU | 8 GPU | GPU power limit [M] |
|---|---|---|---|---|---|---|
| RTX 3090 (RTX 3090, RTX 3090 Ti) | all | 0.174 (134) | 0.214 (31) | 0.214 (18) | 0.184 (8) | 350 W (n=198) |
|   | available | 0.215 (30) | 0.251 (23) | 0.216 (15) | 0.185 (6) |  |
|   | unavailable | 0.167 (104) | 0.175 (8) | 0.120 (3) | 0.134 (2) |  |
| RTX 4090 (RTX 4090) | all | 0.441 (734) | 0.454 (257) | 0.455 (98) | 0.460 (16) | 450 W (n=1128) |
|   | available | 0.441 (720) | 0.454 (245) | 0.467 (85) | 0.467 (14) |  |
|   | unavailable | 0.410 (14) | 0.442 (12) | 0.440 (13) | 0.447 (2) |  |
| RTX 5090 (RTX 5090) | all | 0.588 (71) | 0.601 (53) | 0.635 (28) | 0.600 (23) | 575 W (n=181) |
|   | available | 0.589 (49) | 0.558 (32) | 0.601 (18) | 0.600 (17) |  |
|   | unavailable | 0.535 (22) | 0.641 (21) | 0.667 (10) | 0.620 (6) |  |
| RTX PRO 6000 (RTX PRO 6000 WS) | all | 1.448 (12) | 1.467 (8) | 1.567 (6) | 1.594 (6) | 600 W (n=32) |
|   | available | 1.730 (9) | 1.535 (3) | 1.668 (3) | 1.667 (3) |  |
|   | unavailable | 1.361 (3) | 1.467 (5) | 1.467 (3) | 1.493 (3) |  |
| L40S (L40S) | all | 0.681 (20) | 0.734 (11) | 0.467 (10) | 0.467 (6) | 350 W (n=47) |
|   | available | 0.681 (16) | 0.734 (7) | 0.467 (10) | 0.467 (6) |  |
|   | unavailable | 0.672 (4) | 0.751 (4) | – | – |  |
| A100 (A100 PCIE) | all | 0.802 (33) | 0.801 (21) | 0.847 (8) | 0.800 (5) | 300 W (n=67) |
|   | available | 0.802 (22) | 0.801 (15) | 0.800 (7) | 0.800 (5) |  |
|   | unavailable | 0.646 (11) | 0.768 (6) | 0.934 (1) | – |  |
| H100 (H100 SXM) | all | 2.335 (15) | 2.161 (11) | 1.734 (6) | 3.400 (2) | 700 W (n=34) |
|   | available | 3.371 (10) | 3.369 (6) | 1.734 (3) | – |  |
|   | unavailable | 2.161 (5) | 1.734 (5) | 1.734 (3) | 3.400 (2) |  |
| H200 (H200) | all | 4.672 (8) | 4.607 (5) | 4.485 (8) | 4.507 (6) | 700 W (n=27) |
|   | available | 4.672 (5) | 4.606 (3) | 4.485 (6) | 4.507 (4) |  |
|   | unavailable | 4.672 (3) | 4.640 (2) | 4.080 (2) | 4.113 (2) |  |
| B200 (B200) | all | 7.501 (10) | 7.658 (12) | 7.502 (18) | 7.501 (14) | 1000 W (n=54) |
|   | available | 7.751 (6) | 7.813 (8) | 7.502 (14) | 7.501 (9) |  |
|   | unavailable | 7.501 (4) | 7.502 (4) | 7.502 (4) | 7.501 (5) |  |

## 5. Worked example (first month, base case)

**RTX 5090 ×8, Texas, USA** — CAPEX $70,000 (GPUs $56,000, platform $14,000, import/freight $0)

- Renter-side revenue: 8 GPUs × $0.600/h [M] × 730 h × 60% [A] = $2,103
- Marketplace fee 25% [A]: −$526 → host revenue $1,577
- Power: 4.33 kW average incl. PUE 1.3 → 3,160 kWh × $0.090/kWh = −$284 ($0.081 per rented GPU-hour)
- Internet, maintenance, insurance: −$383
- EBITDA $910/month; book depreciation $1,264/month (straight-line to resale value $24,500)
- After tax over 36 months: net -$24,295, IRR -17% (pre-tax -17%), payback not within horizon

**RTX 5090 ×8, Nuevo Leon, Mexico (CFE GDMTH)** — CAPEX $73,500 (GPUs $56,000, platform $14,000, import/freight $3,500)

- Renter-side revenue: 8 GPUs × $0.600/h [M] × 730 h × 60% [A] = $2,103
- Marketplace fee 25% [A]: −$526 → host revenue $1,577
- Power: 4.33 kW average incl. PUE 1.3 → 3,160 kWh × $0.105/kWh = −$332 ($0.095 per rented GPU-hour)
- Internet, maintenance, insurance: −$365
- EBITDA $881/month; book depreciation $1,327/month (straight-line to resale value $25,725)
- After tax over 36 months: net -$27,606, IRR -18% (pre-tax -18%), payback not within horizon

**H200 ×8, Texas, USA** — CAPEX $370,000 (GPUs $370,000, platform $0, import/freight $0)

- Renter-side revenue: 8 GPUs × $4.507/h [M] × 730 h × 60% [A] = $15,793
- Marketplace fee 25% [A]: −$3,948 → host revenue $11,845
- Power: 8.68 kW average incl. PUE 1.3 → 6,339 kWh × $0.090/kWh = −$571 ($0.163 per rented GPU-hour)
- Internet, maintenance, insurance: −$1,383
- EBITDA $9,891/month; book depreciation $6,681/month (straight-line to resale value $129,500)
- After tax over 36 months: net $22,854, IRR 3% (pre-tax 4%), payback 36 months

## 6. Assumptions register [A]

- Electricity Texas, USA: **$0.090/kWh** (0.090 USD/kWh)
- Electricity Nuevo Leon, Mexico (CFE GDMTH): **$0.105/kWh** (2.085 MXN/kWh = energy 1.577 + distribution 0.158 + other 0.35, at 19.87 MXN/USD)
- marketplace_fee: **0.25** — external_source, confidence medium, 2026-12-18. Vast.ai FAQ (https://cdn.vast.ai/faq/): hosts receive 75% of revenue. Several 2026 third-party guides claim no host fee since 2024 (unconfirmed); run sensitivity at 0.0.
- utilization: **{'low': 0.4, 'base': 0.6, 'high': 0.8}** — author_assumption, confidence low, 2026-12-18. No public occupancy data for a new host. Replace with the observed unavailability ratio once the collector has balanced sweeps (proxy, not confirmed rentals).
- price_decline_per_year: **0.15** — author_assumption, confidence low, 2026-12-18. Rental prices fall as newer GPUs arrive. Late-2026 reports show some prices rising (e.g. https://www.amcompute.com/gpu-server-values), so the sign is uncertain; run 0.0 and 0.30.
- price_basis: **all_listings** — author_assumption, confidence medium, 2026-12-18. Listed (asking) prices, not transaction prices. Unavailable listings may be closer to what renters pay but the API does not confirm it.
- power: {'load_when_rented': 0.85, 'load_when_idle': 0.1, 'node_idle_fraction': 0.5, 'node_overhead_w': {'pcie_1': 150, 'pcie_2': 250, 'pcie_4': 500, 'pcie_8': 1000, 'hgx_8_h100': 4500, 'hgx_8_b200': 5500, 'kind': 'author_assumption', 'confidence': 'medium', 'as_of': '2026-12-18', 'source': 'Derived from published OEM system maximums minus GPU power; consumer nodes are author estimates.'}} — author_assumption, confidence medium. Typical AI workloads run GPUs below their power limit; GPU power limits per model are measured from listings (gpu_max_power).
- opex: {'maintenance_fraction_of_capex_per_year': 0.03, 'insurance_fraction_of_capex_per_year': 0.01, 'labor_usd_month': 0} — author_assumption, confidence low. Spares, repairs and insurance as a share of hardware cost; no quotes obtained.
- finance: {'horizon_years': 3, 'resale_fraction_at_end': 0.35, 'resale_fraction_low': 0.15, 'resale_fraction_high': 0.5} — author_assumption, confidence low. Used H100 nodes ~$195k vs ~$285k new (Aug 2026, small sample: https://www.amcompute.com/gpu-server-values) suggests strong resale in a tight market; 35% after 3 years is a conservative base.
- platform_usd: {'pcie_1': 1500, 'pcie_2': 2500, 'pcie_4': 6000, 'pcie_8': 14000} — author_assumption, confidence low. No quotes; 8 large consumer cards need a special chassis (blower or riser builds) and may not fit at all.
- Texas, USA: PUE 1.3, internet $150/mo, import cost 0%, income tax 21%, tax depreciation `bonus_100`, discount rate 12%. Sources: Electricity: Texas commercial all-in average ~8.96 c/kWh (Aug 2026), industrial ~6.3-7.2 c/kWh, per secondary sites citing EIA Table 5.6.A (https://gridpusle.com/news/commercial-electricity-rate-hub-february-2026-eia, https://datacenterscope.com/power/electricity-cost-by-state/). Verify against EIA. PUE 1.30 (hot climate, own site with air cooling): author assumption. Internet $150/month business fiber: author assumption. Tax: 21% US federal corporate rate; Texas has no state income tax (franchise tax ~0.75% of margin ignored). 100% bonus depreciation per the 2025 US tax law: VERIFY with a tax advisor.
- Nuevo Leon, Mexico (CFE GDMTH): PUE 1.3, internet $120/mo, import cost 5%, income tax 30%, tax depreciation `straight_line_rate_0.30`, discount rate 12%. Sources: Electricity: CFE GDMTH Dec 2026 energy charges base 1.0470 / intermedia 1.7150 / punta 2.0003 MXN/kWh and distribution 115.34 MXN/kW-month (https://batuenergy.com/tarifas/gdmth); the division matching Nuevo Leon was not confirmed. Capacity and other charges were not found and are an author assumption. IVA excluded (creditable for a business). FX 19.87 MXN/USD: Banxico FIX 2026-12-14 (https://www.banxico.org.mx/apps/dao-web/4/52/Fix48.html?fecha=14-12-2026). Import: graphics cards and servers assumed 0% IGI under the applicable tariff code; VERIFY with a customs broker (2025-2026 tariff changes on non-FTA origins). Tax: ISR 30%; 30%/year depreciation for computer equipment (LISR art. 34): VERIFY with a contador.

| Model | Hardware price [A] | Condition | Confidence | Source |
|---|---|---|---|---|
| RTX 3090 | $1,500 per card | used | medium | Used RTX 3090 ~$1,400-1,600 (late 2026 trackers: https://www.mindstudio.ai/blog/best-local-ai-gpu-prices-2026, https://runaihome.com/blog/rtx-5090-vs-rtx-4090-vs-used-3090-local-ai-2026/) |
| RTX 4090 | $3,000 per card | used | medium | Used RTX 4090 ~$3,000 (Oct 2026: https://openclawdc.com/blog/how-to-buy-a-used-rtx-4090-safely/); some sources $2,300-2,800. |
| RTX 5090 | $7,000 per card | new | medium | RTX 5090 new ~$7,000-7,249, used ~$6,500-7,850 (Dec 2026: https://freakyjolly.com/rtx-5090-price/, https://gpudojo.com/rtx-5090); MSRP $1,999 not available. |
| RTX PRO 6000 | $19,999 per card | new | low | Single thin sample: median $19,999 from 5 eBay/Amazon listings (https://www.mindstudio.ai/blog/best-local-ai-gpu-prices-2026). No multi-source price found. |
| L40S | $7,300 per card | used | medium | Used L40S median sold $7,300 (8 sales), range $5,500-9,000 (https://www.buysellram.com/blog/ai-gpu-market-update/, https://compute.exchange/hardware-market/used-gpus/used-l40s) |
| A100 | $15,700 per card | used | low | Used A100 80GB PCIe median sold $15,700 (12 sales), asking $12,500-25,000 (https://www.buysellram.com/blog/ai-gpu-market-update/). SXM modules are cheaper ($7,000-9,500) but need an HGX A100 baseboard. |
| H100 | $285,000 per 8-GPU system | new | medium | 8-GPU HGX H100 typical OEM ~$285k (range $250-320k); used node ~$195k Aug 2026 (https://intuitionlabs.ai/articles/data-center-gpu-prices, https://www.amcompute.com/gpu-server-values) |
| H200 | $370,000 per 8-GPU system | new | medium | 8-GPU HGX H200 typical ~$370k (range $320-420k); used ~$348.5k Aug 2026 (https://www.mercatus-ai.com/blog/h200-server-price, https://www.amcompute.com/gpu-server-values) |
| B200 | $450,000 per 8-GPU system | new | medium | 8-GPU HGX B200 typical ~$450k (range $400-500k; BIZON from $496,728 on 2026-12-07) (https://www.mercatus-ai.com/blog/b200-server-price) |

## 7. What this model does not capture

- Real occupancy: Vast.ai exposes no confirmed rental data for non-host accounts; utilization is assumed.
- Transaction prices, discounts for reserved rentals, interruptible (bid) income, storage and bandwidth income.
- Downtime, verification delays, reliability penalties, hardware failures beyond the maintenance allowance.
- Financing costs, working capital, Mexican IVA timing, PTU, Texas franchise tax, state sales tax on hardware.
- Colocation (the model assumes an owned/rented site with its own cooling, at the PUE shown).
