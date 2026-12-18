# Phase 3 — profitability model: reading the first run (2026-12-18)

The generated report is `docs/phase3_profitability_initial.md`. Rebuild it with
`gpumi profit --report docs/phase3_profitability_initial.md`. It uses collector data automatically
once the collector holds offers from the last 7 days.

## What the first run says (one 25-minute Phase 1 snapshot of listing prices)

- **At late-2026 hardware prices, only the newest datacenter systems clear a 12% hurdle in the base
  case.** B200 ×8 is the only build with positive NPV (Texas IRR about 19%, Mexico about 14%; break-even
  utilization 53–58%). H200 ×8 is near break-even (IRR 1–3%, break-even utilization 73–80%).
- **Consumer and pro cards lose money in the base case.** The RTX 5090 costs about $7,000 (3.5× MSRP)
  but lists at about $0.60/GPU-hour; the used RTX 3090 and 4090 earn too little to cover a
  $120–150/month internet line plus a 25% fee on small nodes. Larger nodes (4–8 GPUs) dilute the
  fixed costs but still fall short.
- **Texas vs Mexico.** Texas comes out slightly ahead in almost every row: cheaper power ($0.090 vs
  about $0.105/kWh under the GDMTH estimate), no import cost, and immediate (bonus) tax depreciation
  vs a 30% income tax with 30%/yr depreciation. Electricity takes about 4% of host
  revenue for the B200 and H200, about 18–20% for 8 × RTX 4090/5090, and up to about 47% for a
  single RTX 3090. Location matters most for consumer cards, but hardware price, fee and occupancy
  still dominate.
- **The three assumptions that move the answer most** (from section 3 of the report):
  1. Marketplace fee: 25% (Vast FAQ) vs 0% (unconfirmed claims) moves IRR by about 10–20 points.
  2. Price trajectory: no decline vs 30%/yr moves IRR by about 20 points.
  3. Utilization: each ±20 points moves IRR by about 10–20 points; it is not measured.

## Limits of this first run

- **Prices** are listed asking prices from one snapshot, not transaction prices. For some
  model × size cells there are only 5–8 listings.
- **Utilization** is an assumption. The collector's available/unavailable data gives an
  *observed unavailability* proxy once balanced sweeps exist; it is still not confirmed rentals.
- **Hardware prices** come from secondary 2026 sources of varying quality. The RTX PRO 6000 figure
  rests on 5 listings. Electricity for Mexico combines sourced energy and distribution charges with
  an unsourced allowance for capacity and other charges, and the CFE division was not confirmed.
- **Taxes** are simplified (federal 21% with 100% bonus depreciation in Texas; ISR 30% with
  30%/yr depreciation in Mexico). Verify with an advisor before using them for a decision.

## Next steps for Phase 3

1. Feed the model from collector data (multi-day medians, price trends per model).
2. Add the observed-unavailability proxy per model as an optional utilization input, clearly labelled.
3. Market analytics: price distributions, supply trends, geography, and the 1/2/4/8 GPU comparison
   over time.
