# GPU hosting profitability on Vast.ai — model run 2026-12-19 04:49 UTC

Labels: **[M]** measured from Vast.ai listings · **[A]** assumption (sourced or author estimate, see register below) · **[E]** model estimate from [M] and [A].

Market data [M]: collector Parquet (964 offers, last 7 days); Phase 1 snapshot for 78 GPU names not yet swept (2744 offers), 2026-12-19 00:10 – 2026-12-19 04:45 UTC; Phase 1 2026-12-18 17:47 – 2026-12-18 18:11 UTC. Prices are **listed** prices (all listings), not confirmed transaction prices. Occupancy is **not measured**; it is an assumption.

## 1. Base case: one node per model, configuration and location

Utilization 60% [A] · marketplace fee 25% [A] · rental price decline 15%/yr [A] · horizon 3 years · resale 35% of CAPEX [A].

| Model | GPUs | Location | Price $/GPU-h [M] | CAPEX [A] | Host revenue/mo [E] | Electricity/mo [E] | EBITDA/mo [E] | Payback [E] | IRR after tax [E] | NPV @12% [E] | ROI [E] | Break-even utilization [E] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RTX 3090 | 1 | Texas | 0.174 (n=134) | $3,125 | $57 | $27 | -$130 | > horizon | -83% | -$6,624 | -228% | > 100% |
| RTX 3090 | 1 | Nuevo Leon | 0.174 (n=134) | $3,281 | $57 | $31 | -$105 | > horizon | -75% | -$5,980 | -193% | > 100% |
| RTX 3090 | 2 | Texas | 0.214 (n=31) | $5,750 | $141 | $50 | -$78 | > horizon | -58% | -$7,520 | -132% | > 100% |
| RTX 3090 | 2 | Nuevo Leon | 0.214 (n=31) | $6,038 | $141 | $58 | -$58 | > horizon | -52% | -$7,105 | -116% | > 100% |
| RTX 3090 | 4 | Texas | 0.214 (n=18) | $12,500 | $281 | $100 | -$11 | > horizon | -39% | -$11,349 | -85% | > 100% |
| RTX 3090 | 4 | Nuevo Leon | 0.214 (n=18) | $13,125 | $281 | $116 | $1 | > horizon | -37% | -$11,473 | -80% | > 100% |
| RTX 3090 | 8 | Texas | 0.184 (n=8) | $27,000 | $483 | $200 | $43 | > horizon | -34% | -$21,793 | -72% | > 100% |
| RTX 3090 | 8 | Nuevo Leon | 0.184 (n=8) | $28,350 | $483 | $233 | $35 | > horizon | -34% | -$23,038 | -73% | > 100% |
| RTX 4090 | 1 | Texas | 0.441 (n=734) | $4,750 | $145 | $31 | -$52 | > horizon | -56% | -$6,000 | -127% | > 100% |
| RTX 4090 | 1 | Nuevo Leon | 0.441 (n=734) | $4,988 | $145 | $37 | -$28 | > horizon | -48% | -$5,449 | -107% | > 100% |
| RTX 4090 | 2 | Texas | 0.454 (n=257) | $9,000 | $298 | $59 | $59 | > horizon | -32% | -$6,713 | -66% | > 100% |
| RTX 4090 | 2 | Nuevo Leon | 0.454 (n=257) | $9,450 | $298 | $69 | $77 | > horizon | -28% | -$6,484 | -59% | > 100% |
| RTX 4090 | 4 | Texas | 0.455 (n=98) | $19,000 | $597 | $119 | $265 | > horizon | -19% | -$9,696 | -38% | > 100% |
| RTX 4090 | 4 | Nuevo Leon | 0.455 (n=98) | $19,950 | $597 | $138 | $272 | > horizon | -19% | -$10,192 | -38% | > 100% |
| RTX 4090 | 8 | Texas | 0.460 (n=16) | $40,000 | $1,210 | $237 | $689 | > horizon | -13% | -$16,162 | -25% | > 100% |
| RTX 4090 | 8 | Nuevo Leon | 0.460 (n=16) | $42,000 | $1,210 | $277 | $673 | > horizon | -14% | -$18,150 | -28% | > 100% |
| RTX 5090 | 1 | Texas | 0.588 (n=71) | $6,500 | $193 | $37 | -$16 | > horizon | -44% | -$6,485 | -95% | > 100% |
| RTX 5090 | 1 | Nuevo Leon | 0.588 (n=71) | $6,825 | $193 | $43 | $7 | > horizon | -38% | -$6,038 | -82% | > 100% |
| RTX 5090 | 2 | Texas | 0.601 (n=53) | $12,500 | $395 | $71 | $132 | > horizon | -24% | -$7,680 | -50% | > 100% |
| RTX 5090 | 2 | Nuevo Leon | 0.601 (n=53) | $13,125 | $395 | $83 | $148 | > horizon | -23% | -$7,660 | -46% | > 100% |
| RTX 5090 | 4 | Texas | 0.635 (n=28) | $26,000 | $834 | $142 | $455 | > horizon | -13% | -$10,568 | -25% | > 100% |
| RTX 5090 | 4 | Nuevo Leon | 0.635 (n=28) | $27,300 | $834 | $166 | $457 | > horizon | -14% | -$11,480 | -27% | > 100% |
| RTX 5090 | 8 | Texas | 0.600 (n=23) | $54,000 | $1,577 | $284 | $963 | > horizon | -11% | -$20,510 | -22% | > 100% |
| RTX 5090 | 8 | Nuevo Leon | 0.600 (n=23) | $56,700 | $1,577 | $332 | $937 | > horizon | -13% | -$23,331 | -26% | > 100% |
| RTX PRO 6000 | 1 | Texas | 1.421 (n=162) | $17,250 | $467 | $36 | $223 | > horizon | -19% | -$8,896 | -38% | > 100% |
| RTX PRO 6000 | 1 | Nuevo Leon | 1.421 (n=162) | $18,112 | $467 | $42 | $244 | > horizon | -17% | -$8,901 | -35% | > 100% |
| RTX PRO 6000 | 2 | Texas | 1.429 (n=103) | $34,000 | $939 | $69 | $607 | > horizon | -10% | -$12,585 | -21% | 99% |
| RTX PRO 6000 | 2 | Nuevo Leon | 1.429 (n=103) | $35,700 | $939 | $80 | $620 | > horizon | -11% | -$13,468 | -22% | > 100% |
| RTX PRO 6000 | 4 | Texas | 1.467 (n=48) | $69,000 | $1,928 | $138 | $1,411 | > horizon | -6% | -$20,223 | -12% | 91% |
| RTX PRO 6000 | 4 | Nuevo Leon | 1.467 (n=48) | $72,450 | $1,928 | $160 | $1,406 | > horizon | -7% | -$22,944 | -15% | 99% |
| RTX PRO 6000 | 8 | Texas | 1.560 (n=13) | $140,000 | $4,100 | $275 | $3,208 | > horizon | -2% | -$31,606 | -4% | 84% |
| RTX PRO 6000 | 8 | Nuevo Leon | 1.560 (n=13) | $147,000 | $4,100 | $321 | $3,170 | > horizon | -4% | -$38,043 | -8% | 91% |
| L40S | 1 | Texas | 0.671 (n=33) | $10,000 | $221 | $27 | $10 | > horizon | -36% | -$8,477 | -77% | > 100% |
| L40S | 1 | Nuevo Leon | 0.671 (n=33) | $10,500 | $221 | $31 | $34 | > horizon | -32% | -$8,127 | -69% | > 100% |
| L40S | 2 | Texas | 0.681 (n=25) | $19,500 | $447 | $50 | $182 | > horizon | -23% | -$11,717 | -48% | > 100% |
| L40S | 2 | Nuevo Leon | 0.681 (n=25) | $20,475 | $447 | $58 | $201 | > horizon | -22% | -$11,888 | -46% | > 100% |
| L40S | 4 | Texas | 0.600 (n=24) | $40,000 | $789 | $100 | $405 | > horizon | -21% | -$22,325 | -43% | > 100% |
| L40S | 4 | Nuevo Leon | 0.600 (n=24) | $42,000 | $789 | $116 | $412 | > horizon | -21% | -$23,621 | -43% | > 100% |
| L40S | 8 | Texas | 0.667 (n=14) | $82,000 | $1,752 | $200 | $1,129 | > horizon | -15% | -$37,505 | -31% | > 100% |
| L40S | 8 | Nuevo Leon | 0.667 (n=14) | $86,100 | $1,752 | $233 | $1,112 | > horizon | -16% | -$41,093 | -33% | > 100% |
| A100 | 1 | Texas | 0.802 (n=33) | $17,000 | $263 | $24 | $32 | > horizon | -32% | -$13,319 | -69% | > 100% |
| A100 | 1 | Nuevo Leon | 0.802 (n=33) | $17,850 | $263 | $28 | $56 | > horizon | -30% | -$13,254 | -65% | > 100% |
| A100 | 2 | Texas | 0.801 (n=21) | $33,500 | $526 | $45 | $219 | > horizon | -25% | -$21,566 | -53% | > 100% |
| A100 | 2 | Nuevo Leon | 0.801 (n=21) | $35,175 | $526 | $53 | $236 | > horizon | -24% | -$22,310 | -52% | > 100% |
| A100 | 4 | Texas | 0.847 (n=8) | $68,000 | $1,113 | $91 | $646 | > horizon | -20% | -$37,937 | -43% | > 100% |
| A100 | 4 | Nuevo Leon | 0.847 (n=8) | $71,400 | $1,113 | $106 | $650 | > horizon | -21% | -$40,378 | -44% | > 100% |
| A100 | 8 | Texas | 0.800 (n=5) | $138,000 | $2,103 | $181 | $1,312 | > horizon | -20% | -$76,057 | -42% | > 100% |
| A100 | 8 | Nuevo Leon | 0.800 (n=5) | $144,900 | $2,103 | $211 | $1,289 | > horizon | -21% | -$81,937 | -44% | > 100% |
| H100 | 8 | Texas | 3.067 (n=7) | $285,000 | $8,060 | $571 | $6,389 | > horizon | -3% | -$66,993 | -5% | 85% |
| H100 | 8 | Nuevo Leon | 3.067 (n=7) | $299,250 | $8,060 | $665 | $6,277 | > horizon | -5% | -$81,095 | -9% | 93% |
| H200 | 8 | Texas | 4.444 (n=14) | $370,000 | $11,680 | $571 | $9,726 | 36 mo | 3% | -$54,208 | 5% | 74% |
| H200 | 8 | Nuevo Leon | 4.444 (n=14) | $388,500 | $11,680 | $665 | $9,600 | 36 mo | 1% | -$69,945 | 1% | 81% |
| B200 | 8 | Texas | 7.813 (n=25) | $450,000 | $20,532 | $752 | $18,130 | 32 mo | 22% | $61,387 | 37% | 51% |
| B200 | 8 | Nuevo Leon | 7.813 (n=25) | $472,500 | $20,532 | $876 | $17,961 | 36 mo | 16% | $25,555 | 28% | 56% |

`*` price from all offer sizes of that model (fewer than 3 listings of that exact size).
HGX models (H100, H200, B200) are only built as 8-GPU systems and priced with SXM listings.

- RTX 3090 ×8: 8 consumer cards need a special chassis (blower or riser build); availability not verified
- RTX 4090 ×8: 8 consumer cards need a special chassis (blower or riser build); availability not verified
- RTX 5090 ×8: 8 consumer cards need a special chassis (blower or riser build); availability not verified

## 2. Sensitivity: utilization [A] (after-tax IRR / NPV, Texas vs Mexico)

| Build | util 40% | util 60% | util 80% |
|---|---|---|---|
| RTX 4090 ×8 | TX -24% / -$24,399<br>MX -24% / -$26,112 | TX -13% / -$16,162<br>MX -14% / -$18,150 | TX -1% / -$7,926<br>MX -3% / -$10,188 |
| RTX 5090 ×8 | TX -22% / -$31,361<br>MX -23% / -$33,842 | TX -11% / -$20,510<br>MX -13% / -$23,331 | TX 1% / -$9,761<br>MX -2% / -$12,820 |
| RTX PRO 6000 ×8 | TX -15% / -$63,168<br>MX -16% / -$69,279 | TX -2% / -$31,606<br>MX -4% / -$38,043 | TX 10% / -$4,734<br>MX 6% / -$12,511 |
| H100 ×8 | TX -15% / -$129,563<br>MX -16% / -$143,110 | TX -3% / -$66,993<br>MX -5% / -$81,095 | TX 9% / -$13,227<br>MX 6% / -$29,226 |
| H200 ×8 | TX -11% / -$142,770<br>MX -13% / -$159,940 | TX 3% / -$54,208<br>MX 1% / -$69,945 | TX 16% / $21,873<br>MX 11% / -$3,620 |
| B200 ×8 | TX 2% / -$73,306<br>MX -0% / -$91,748 | TX 22% / $61,387<br>MX 16% / $25,555 | TX 46% / $193,750<br>MX 33% / $139,439 |

## 3. Sensitivity: other key assumptions (Texas, base utilization, after-tax IRR)

| Build | Base | Fee 0% | Price −25% | No price decline | Price decline 30%/yr | Resale 15% | Resale 50% | Industrial power rate | 5-yr straight-line tax depreciation |
|---|---|---|---|---|---|---|---|---|---|
| RTX 4090 ×8 | -13% | 2% | -23% | -1% | -22% | -27% | -5% | -10% | -13% |
| RTX 5090 ×8 | -11% | 2% | -21% | -0% | -21% | -25% | -3% | -9% | -11% |
| RTX PRO 6000 ×8 | -2% | 11% | -12% | 7% | -12% | -14% | 4% | -1% | -3% |
| H100 ×8 | -3% | 10% | -12% | 6% | -12% | -15% | 4% | -2% | -3% |
| H200 ×8 | 3% | 17% | -8% | 12% | -7% | -8% | 8% | 3% | 2% |
| B200 ×8 | 22% | 46% | 6% | 36% | 8% | 14% | 27% | 22% | 19% |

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
| RTX PRO 6000 (RTX PRO 6000 WS) | all | 1.421 (162) | 1.429 (103) | 1.467 (48) | 1.560 (13) | 550 W (n=337) |
|   | available | 1.442 (32) | 1.441 (9) | 1.468 (3) | 2.267 (1) |  |
|   | unavailable | 1.415 (130) | 1.428 (94) | 1.467 (45) | 1.514 (12) |  |
| L40S (L40S) | all | 0.671 (33) | 0.681 (25) | 0.600 (24) | 0.667 (14) | 350 W (n=98) |
|   | available | 0.668 (13) | 0.667 (7) | 0.467 (8) | 0.467 (3) |  |
|   | unavailable | 0.690 (20) | 0.694 (18) | 0.634 (16) | 0.734 (11) |  |
| A100 (A100 PCIE) | all | 0.802 (33) | 0.801 (21) | 0.847 (8) | 0.800 (5) | 300 W (n=67) |
|   | available | 0.802 (22) | 0.801 (15) | 0.800 (7) | 0.800 (5) |  |
|   | unavailable | 0.646 (11) | 0.768 (6) | 0.934 (1) | – |  |
| H100 (H100 SXM) | all | 2.335 (30) | 2.161 (22) | 2.148 (20) | 3.067 (7) | 700 W (n=79) |
|   | available | 3.131 (11) | 2.748 (6) | 3.368 (4) | – |  |
|   | unavailable | 2.335 (19) | 2.149 (16) | 1.961 (16) | 3.067 (7) |  |
| H200 (H200) | all | 4.672 (9) | 4.606 (11) | 4.606 (12) | 4.444 (14) | 700 W (n=46) |
|   | available | 4.870 (3) | 4.343 (4) | 4.606 (3) | 4.546 (3) |  |
|   | unavailable | 4.641 (6) | 4.607 (7) | 4.606 (9) | 4.343 (11) |  |
| B200 (B200) | all | 7.857 (12) | 7.502 (18) | 7.813 (29) | 7.813 (25) | 1000 W (n=84) |
|   | available | 7.501 (3) | 7.501 (7) | 7.657 (12) | 7.501 (9) |  |
|   | unavailable | 8.213 (9) | 7.503 (11) | 8.127 (17) | 8.126 (16) |  |

## 5. Worked example (first month, base case)

**RTX 5090 ×8, Texas, USA** — CAPEX $54,000 (GPUs $40,000, platform $14,000, import/freight $0)

- Renter-side revenue: 8 GPUs × $0.600/h [M] × 730 h × 60% [A] = $2,103
- Marketplace fee 25% [A]: −$526 → host revenue $1,577
- Power: 4.33 kW average incl. PUE 1.3 → 3,160 kWh × $0.090/kWh = −$284 ($0.081 per rented GPU-hour)
- Internet, maintenance, insurance: −$330
- EBITDA $963/month; book depreciation $975/month (straight-line to resale value $18,900)
- After tax over 36 months: net -$11,975, IRR -11% (pre-tax -11%), payback not within horizon

**RTX 5090 ×8, Nuevo Leon, Mexico (CFE GDMTH)** — CAPEX $56,700 (GPUs $40,000, platform $14,000, import/freight $2,700)

- Renter-side revenue: 8 GPUs × $0.600/h [M] × 730 h × 60% [A] = $2,103
- Marketplace fee 25% [A]: −$526 → host revenue $1,577
- Power: 4.33 kW average incl. PUE 1.3 → 3,160 kWh × $0.105/kWh = −$332 ($0.095 per rented GPU-hour)
- Internet, maintenance, insurance: −$309
- EBITDA $937/month; book depreciation $1,024/month (straight-line to resale value $19,845)
- After tax over 36 months: net -$14,670, IRR -13% (pre-tax -13%), payback not within horizon

**H200 ×8, Texas, USA** — CAPEX $370,000 (GPUs $370,000, platform $0, import/freight $0)

- Renter-side revenue: 8 GPUs × $4.444/h [M] × 730 h × 60% [A] = $15,573
- Marketplace fee 25% [A]: −$3,893 → host revenue $11,680
- Power: 8.68 kW average incl. PUE 1.3 → 6,339 kWh × $0.090/kWh = −$571 ($0.163 per rented GPU-hour)
- Internet, maintenance, insurance: −$1,383
- EBITDA $9,726/month; book depreciation $6,681/month (straight-line to resale value $129,500)
- After tax over 36 months: net $19,124, IRR 3% (pre-tax 3%), payback 36 months

## 6. Assumptions register [A]

- Electricity Texas, USA: **$0.090/kWh** (0.090 USD/kWh)
- Electricity Nuevo Leon, Mexico (CFE GDMTH): **$0.105/kWh** (2.085 MXN/kWh = energy 1.577 + distribution 0.158 + other 0.35, at 19.87 MXN/USD)
- marketplace_fee: **0.25** — external_source, confidence medium, 2026-12-18. Conflicting official statements: FAQ 75/25 vs June-2024 update 'host fee removed, internal surcharge' (rate undisclosed). Effective fee on listed price is unknown in [0, ~0.25].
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
| RTX 3090 | $1,625 per card | used | medium | Revalidated 2026-12-19. eBay SOLD medians: $1,608 (1,112 sales/90d, https://www.pcprice.watch/search/RTX3090), $1,629 (249 US sales, https://gpusold.com/gpu/rtx-3090-24), $1,650 (94 sales, https://www.soldcomps.io/comps/rtx-3090); 30-day median $1,706. No new retail supply. |
| RTX 4090 | $3,250 per card | used | medium | Revalidated 2026-12-19. eBay SOLD median $3,247 (264 sales/90d, range $3,088-3,499); Nov tracker $2,706 (98 sales, https://www.pcprice.watch/gpu-buying-guide/rtx-4090-price-used-and-specs); $3,199 used on Dec 17 (https://bestvaluegpu.com/history/new-and-used-rtx-4090-price-history-and-specs/). Rising trend. |
| RTX 5090 | $5,000 per card | used | low | Revalidated 2026-12-19. Used eBay $4,799-5,009 (asking/tracker, not sold: https://bestvaluegpu.com/history/new-and-used-rtx-5090-price-history-and-specs/). New US retail $6,499-7,485 (Tom's Hardware tracker via https://aliteq.com/gpu-price-surge, https://videocardprices.com/card/nvidia-rtx-5090/); MSRP $1,999 unavailable. |
| RTX PRO 6000 | $15,750 per card | used | low | Revalidated 2026-12-19. Used SOLD $15,000-16,500 (Max-Q $14,500-15,000) (https://siliconcents.com/gpus/nvidia/rtx-pro-6000-blackwell/); lowest used ask $17,000, new $17,999.99 at Amazon (https://videocardprices.com/card/nvidia-rtx-pro-6000-blackwell/); refurbished $19,300-20,000. No public distributor price list (quote-only). |
| L40S | $8,500 per card | used | low | Revalidated 2026-12-19. No sold data found. eBay asks $7,300-10,349; tracker used low $8,799 (https://gpudojo.com/l40s, Nov 2026); certified refurbished $12,799. Earlier sold median $7,300 (8 sales) is stale; prices rose Sep-Nov 2026. |
| A100 | $15,500 per card | used | low | Revalidated 2026-12-19. eBay SOLD median ~$15,500 for 80GB PCIe (7 sales, IQR $15,100-18,000; https://brandmediaworks.com/insights/nvidia-gpu-purchase-price); asks $15,950-17,499; refurbished dealer $22,500 (https://aliteq.com/a100-price). |
| H100 | $285,000 per 8-GPU system | new | medium | 8-GPU HGX H100 typical OEM ~$285k (range $250-320k); used node ~$195k Aug 2026 (https://intuitionlabs.ai/articles/data-center-gpu-prices, https://www.amcompute.com/gpu-server-values) |
| H200 | $370,000 per 8-GPU system | new | medium | 8-GPU HGX H200 typical ~$370k (range $320-420k); used ~$348.5k Aug 2026 (https://www.mercatus-ai.com/blog/h200-server-price, https://www.amcompute.com/gpu-server-values) |
| B200 | $450,000 per 8-GPU system | new | medium | 8-GPU HGX B200 typical ~$450k (range $400-500k; BIZON from $496,728 on 2026-12-07) (https://www.mercatus-ai.com/blog/b200-server-price) |

## 7. What this model does not capture

- Real occupancy: Vast.ai exposes no confirmed rental data for non-host accounts; utilization is assumed.
- Transaction prices, discounts for reserved rentals, interruptible (bid) income, storage and bandwidth income.
- Downtime, verification delays, reliability penalties, hardware failures beyond the maintenance allowance.
- Financing costs, working capital, Mexican IVA timing, PTU, Texas franchise tax, state sales tax on hardware.
- Colocation (the model assumes an owned/rented site with its own cooling, at the PUE shown).
