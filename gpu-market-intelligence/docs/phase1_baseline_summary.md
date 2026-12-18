# Phase 1 baseline summary (measured, sampled)

Source: 5147 offer observations (3129 distinct offer ids, 1746 distinct machines), saved 2026-12-18 17:47–18:12 UTC from live API calls.

**Caveats.** The API returns a server-side sample (docs/phase1_api_discovery.md), so counts are
**lower bounds** of what was listed during that window. Probe queries were not designed as a
census, and big families (3090/4090/5090) were sampled more deeply than others.
**Do not read `Unavail. share` as utilization.** Rentable and non-rentable offers were probed at
very different depths per family (e.g. the 4090 got deep rentable-only slicing), so the column
reflects query design, not market state. A balanced design is a Phase 2 job.
`Unavail.` = machines where only non-rentable offers were seen (rented, reserved or blocked: the cause is not exposed).
Prices are listed on-demand `dph_total / num_gpus` ($/GPU-hour, includes 5 GB storage) over distinct
**rentable** offers. They are asking prices, not transaction prices.

| Family | Machines seen | GPUs on those machines | Machines w/ rentable offer | Machines only unavail. | Unavail. share of machines | $/GPU-h p10 | median | p90 | n offers |
|---|---|---|---|---|---|---|---|---|---|
| RTX 3090 | 147 | 544 | 51 | 96 | 65% | 0.161 | 0.215 | 0.405 | 77 |
| RTX 4090 | 500 | 1888 | 483 | 17 | 3% | 0.373 | 0.442 | 0.667 | 1085 |
| RTX 5090 | 123 | 670 | 88 | 35 | 28% | 0.496 | 0.600 | 1.054 | 126 |
| RTX PRO 6000 | 105 | 586 | 73 | 32 | 30% | 1.334 | 1.600 | 1.938 | 111 |
| L40S | 30 | 161 | 26 | 4 | 13% | 0.467 | 0.641 | 0.734 | 39 |
| A100 | 63 | 359 | 50 | 13 | 21% | 0.601 | 0.800 | 1.326 | 102 |
| H100 | 36 | 157 | 21 | 15 | 42% | 1.871 | 2.668 | 3.735 | 48 |
| H200 | 45 | 259 | 32 | 13 | 29% | 3.734 | 4.268 | 4.606 | 57 |
| B200 | 26 | 201 | 20 | 6 | 23% | 7.501 | 7.503 | 8.001 | 37 |

## Median $/GPU-hour by offer size (rentable offers)

| Family | 1 GPU | 2 GPU | 4 GPU | 8 GPU |
|---|---|---|---|---|
| RTX 3090 | 0.215 (n=30) | 0.251 (n=23) | 0.216 (n=15) | 0.185 (n=6) |
| RTX 4090 | 0.441 (n=721) | 0.454 (n=245) | 0.461 (n=86) | 0.467 (n=14) |
| RTX 5090 | 0.589 (n=52) | 0.558 (n=32) | 0.600 (n=19) | 0.600 (n=17) |
| RTX PRO 6000 | 1.535 (n=52) | 1.535 (n=31) | 1.600 (n=17) | 1.667 (n=11) |
| L40S | 0.681 (n=16) | 0.734 (n=7) | 0.467 (n=10) | 0.467 (n=6) |
| A100 | 0.801 (n=45) | 0.801 (n=29) | 0.800 (n=16) | 0.700 (n=10) |
| H100 | 2.969 (n=24) | 2.667 (n=14) | 2.634 (n=8) | 2.667 (n=1) |
| H200 | 4.268 (n=20) | 4.001 (n=15) | 4.326 (n=14) | 4.382 (n=8) |
| B200 | 7.751 (n=6) | 7.813 (n=8) | 7.502 (n=14) | 7.501 (n=9) |

## Top countries by machines seen (target families)

US: 353, CA: 76, JP: 59, CZ: 57, CN: 52, KR: 44, TW: 43, NO: 30, FR: 28, BG: 28, ES: 25, HU: 20, GB: 19, DE: 19, BR: 15
