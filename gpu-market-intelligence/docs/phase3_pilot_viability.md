# Small pilot viability (1-2 GPUs) — model run 2026-12-19 04:49 UTC

Labels: **[M]** measured (Vast.ai listings) · **[A]** assumption · **[E]** model estimate. Market data [M]: collector Parquet (964 offers, last 7 days); Phase 1 snapshot for 78 GPU names not yet swept (2744 offers), 2026-12-19 00:10 – 2026-12-19 04:45 UTC; Phase 1 2026-12-18 17:47 – 2026-12-18 18:11 UTC. Listed prices, not transaction prices; occupancy is NOT measured.

Base case [A]: utilization 60%, marketplace fee 25% of listed price (conservative bound; see docs/phase3_host_research.md), rental price decline 15%/yr, no facility rent, existing internet line (0 USD), no staff, platform sized to Vast's RAM rule (>= 0.95 x VRAM), RAM $30/GB.
**Payback** below = first month with cumulative cash flow >= 0, **no resale credit**. Pre-tax unless stated.

## 1. Acquisition prices used [A] (revalidated 2026-12-19)

| GPU | Base $/card | Condition | Range seen | New retail | Confidence |
|---|---|---|---|---|---|
| RTX 3090 | $1,625 | used | $1,555–$1,706 | – | medium |
| RTX 4090 | $3,250 | used | $2,706–$3,499 | – | medium |
| RTX 5090 | $5,000 | used | $4,799–$5,600 | $6,995 | low |
| RTX PRO 6000 | $15,750 | used | $14,500–$17,000 | $18,000 | low |
| L40S | $8,500 | used | $7,300–$10,349 | $12,799 | low |
| A100 | $15,500 | used | $15,100–$18,000 | $22,500 | low |

Sources are in `src/gpumi/profit/assumptions.toml` (field `source`). Sold prices are used where found; otherwise asking prices, which overstate transaction prices. No public wholesale/distributor price lists were found for these cards (quote-only).

## 2. One-GPU vs two-GPU pilots (base case)

| GPU | N | Location | Price $/GPU-h [M] (n) | CAPEX [E] | of which platform | RAM GB | Host rev/mo [E] | Electricity/mo [E] | EBITDA/mo [E] | Payback pre-tax [E] | Payback after-tax [E] | IRR 36 mo incl. resale [E] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RTX 3090 | 1 | texas | $0.17 (134) | $3,785 | $2,160 | 32 | $57 | $27 | $18 | >120 | >120 | -28% |
| RTX 3090 | 1 | mexico | $0.17 (134) | $3,974 | $2,160 | 32 | $57 | $31 | $13 | >120 | >120 | -30% |
| RTX 3090 | 2 | texas | $0.21 (31) | $6,590 | $3,340 | 48 | $141 | $50 | $69 | >120 | >120 | -21% |
| RTX 3090 | 2 | mexico | $0.21 (31) | $6,920 | $3,340 | 48 | $141 | $58 | $59 | >120 | >120 | -23% |
| RTX 4090 | 1 | texas | $0.44 (734) | $5,410 | $2,160 | 32 | $145 | $31 | $96 | >120 | >120 | -10% |
| RTX 4090 | 1 | mexico | $0.44 (734) | $5,680 | $2,160 | 32 | $145 | $37 | $89 | >120 | >120 | -13% |
| RTX 4090 | 2 | texas | $0.45 (257) | $9,840 | $3,340 | 48 | $298 | $59 | $206 | >120 | >120 | -6% |
| RTX 4090 | 2 | mexico | $0.45 (257) | $10,332 | $3,340 | 48 | $298 | $69 | $195 | >120 | >120 | -9% |
| RTX 5090 | 1 | texas | $0.59 (71) | $7,160 | $2,160 | 32 | $193 | $37 | $132 | >120 | >120 | -9% |
| RTX 5090 | 1 | mexico | $0.59 (71) | $7,518 | $2,160 | 32 | $193 | $43 | $125 | >120 | >120 | -12% |
| RTX 5090 | 2 | texas | $0.60 (53) | $13,820 | $3,820 | 64 | $395 | $71 | $278 | >120 | >120 | -7% |
| RTX 5090 | 2 | mexico | $0.60 (53) | $14,511 | $3,820 | 64 | $395 | $83 | $264 | >120 | >120 | -10% |
| RTX PRO 6000 | 1 | texas | $1.42 (162) | $19,830 | $4,080 | 96 | $467 | $36 | $365 | >120 | >120 | -8% |
| RTX PRO 6000 | 1 | mexico | $1.42 (162) | $20,822 | $4,080 | 96 | $467 | $42 | $355 | >120 | >120 | -10% |
| RTX PRO 6000 | 2 | texas | $1.43 (103) | $39,160 | $7,660 | 192 | $939 | $69 | $739 | >120 | >120 | -7% |
| RTX PRO 6000 | 2 | mexico | $1.43 (103) | $41,118 | $7,660 | 192 | $939 | $80 | $721 | >120 | >120 | -9% |
| L40S | 1 | texas | $0.67 (33) | $11,140 | $2,640 | 48 | $221 | $27 | $157 | >120 | >120 | -14% |
| L40S | 1 | mexico | $0.67 (33) | $11,697 | $2,640 | 48 | $221 | $31 | $150 | >120 | >120 | -16% |
| L40S | 2 | texas | $0.68 (25) | $21,780 | $4,780 | 96 | $447 | $50 | $325 | >120 | >120 | -13% |
| L40S | 2 | mexico | $0.68 (25) | $22,869 | $4,780 | 96 | $447 | $58 | $313 | >120 | >120 | -15% |
| A100 | 1 | texas | $0.80 (33) | $19,580 | $4,080 | 96 | $263 | $24 | $174 | >120 | >120 | -20% |
| A100 | 1 | mexico | $0.80 (33) | $20,559 | $4,080 | 96 | $263 | $28 | $167 | >120 | >120 | -21% |
| A100 | 2 | texas | $0.80 (21) | $38,660 | $7,660 | 192 | $526 | $45 | $352 | >120 | >120 | -20% |
| A100 | 2 | mexico | $0.80 (21) | $40,593 | $7,660 | 192 | $526 | $53 | $338 | >120 | >120 | -21% |

## 3. Reverse analysis: maximum GPU price per card for a target payback [E]

Highest per-card acquisition price at which cumulative cash flow reaches zero by the target month (no resale). Platform cost is held fixed. **Headroom** = max price / current base price.

### Fee 25% of listed price

| GPU | N | Location | Current $/card [A] | Max @18 mo pre-tax | Max @24 mo pre-tax | Max @36 mo pre-tax | Max @24 mo after-tax | Headroom @24 mo pre-tax |
|---|---|---|---|---|---|---|---|---|
| RTX 3090 | 1 | texas | $1,625 | – | – | – | – | – |
| RTX 3090 | 1 | mexico | $1,625 | – | – | – | – | – |
| RTX 3090 | 2 | texas | $1,625 | – | – | – | – | – |
| RTX 3090 | 2 | mexico | $1,625 | – | – | – | – | – |
| RTX 4090 | 1 | texas | $3,250 | – | – | $545 | – | – |
| RTX 4090 | 1 | mexico | $3,250 | – | – | $257 | – | – |
| RTX 4090 | 2 | texas | $3,250 | $88 | $518 | $1,194 | $518 | 0.16x |
| RTX 4090 | 2 | mexico | $3,250 | – | $310 | $907 | $38 | 0.10x |
| RTX 5090 | 1 | texas | $5,000 | $140 | $704 | $1,592 | $704 | 0.14x |
| RTX 5090 | 1 | mexico | $5,000 | – | $437 | $1,225 | $81 | 0.09x |
| RTX 5090 | 2 | texas | $5,000 | $481 | $1,071 | $2,003 | $1,071 | 0.21x |
| RTX 5090 | 2 | mexico | $5,000 | $272 | $804 | $1,637 | $432 | 0.16x |
| RTX PRO 6000 | 1 | texas | $15,750 | $2,391 | $4,036 | $6,718 | $4,036 | 0.26x |
| RTX PRO 6000 | 1 | mexico | $15,750 | $1,986 | $3,523 | $6,021 | $2,481 | 0.22x |
| RTX PRO 6000 | 2 | texas | $15,750 | $2,707 | $4,371 | $7,086 | $4,371 | 0.28x |
| RTX PRO 6000 | 2 | mexico | $15,750 | $2,304 | $3,860 | $6,392 | $2,807 | 0.25x |
| L40S | 1 | texas | $8,500 | $253 | $979 | $2,150 | $979 | 0.12x |
| L40S | 1 | mexico | $8,500 | $43 | $713 | $1,787 | $254 | 0.08x |
| L40S | 2 | texas | $8,500 | $578 | $1,326 | $2,534 | $1,326 | 0.16x |
| L40S | 2 | mexico | $8,500 | $370 | $1,061 | $2,173 | $589 | 0.12x |
| A100 | 1 | texas | $15,500 | – | $410 | $1,884 | $410 | 0.03x |
| A100 | 1 | mexico | $15,500 | – | $111 | $1,477 | – | 0.01x |
| A100 | 2 | texas | $15,500 | – | $693 | $2,181 | $693 | 0.04x |
| A100 | 2 | mexico | $15,500 | – | $398 | $1,780 | – | 0.03x |

### Fee 0% of listed price

| GPU | N | Location | Current $/card [A] | Max @18 mo pre-tax | Max @24 mo pre-tax | Max @36 mo pre-tax | Max @24 mo after-tax | Headroom @24 mo pre-tax |
|---|---|---|---|---|---|---|---|---|
| RTX 3090 | 1 | texas | $1,625 | – | – | – | – | – |
| RTX 3090 | 1 | mexico | $1,625 | – | – | – | – | – |
| RTX 3090 | 2 | texas | $1,625 | – | – | – | – | – |
| RTX 3090 | 2 | mexico | $1,625 | – | – | – | – | – |
| RTX 4090 | 1 | texas | $3,250 | $240 | $835 | $1,783 | $835 | 0.26x |
| RTX 4090 | 1 | mexico | $3,250 | $42 | $583 | $1,436 | $207 | 0.18x |
| RTX 4090 | 2 | texas | $3,250 | $842 | $1,467 | $2,467 | $1,467 | 0.45x |
| RTX 4090 | 2 | mexico | $3,250 | $643 | $1,214 | $2,119 | $819 | 0.37x |
| RTX 5090 | 1 | texas | $5,000 | $1,117 | $1,934 | $3,242 | $1,934 | 0.39x |
| RTX 5090 | 1 | mexico | $5,000 | $861 | $1,609 | $2,796 | $1,092 | 0.32x |
| RTX 5090 | 2 | texas | $5,000 | $1,480 | $2,327 | $3,688 | $2,327 | 0.47x |
| RTX 5090 | 2 | mexico | $5,000 | $1,223 | $2,001 | $3,242 | $1,465 | 0.40x |
| RTX PRO 6000 | 1 | texas | $15,750 | $4,752 | $7,009 | $10,704 | $7,009 | 0.44x |
| RTX PRO 6000 | 1 | mexico | $15,750 | $4,235 | $6,354 | $9,817 | $4,925 | 0.40x |
| RTX PRO 6000 | 2 | texas | $15,750 | $5,081 | $7,359 | $11,093 | $7,359 | 0.47x |
| RTX PRO 6000 | 2 | mexico | $15,750 | $4,564 | $6,706 | $10,208 | $5,263 | 0.43x |
| L40S | 1 | texas | $8,500 | $1,368 | $2,383 | $4,033 | $2,383 | 0.28x |
| L40S | 1 | mexico | $8,500 | $1,105 | $2,050 | $3,580 | $1,408 | 0.24x |
| L40S | 2 | texas | $8,500 | $1,709 | $2,750 | $4,443 | $2,750 | 0.32x |
| L40S | 2 | mexico | $8,500 | $1,447 | $2,417 | $3,991 | $1,759 | 0.28x |
| A100 | 1 | texas | $15,500 | $835 | $2,088 | $4,133 | $2,088 | 0.13x |
| A100 | 1 | mexico | $15,500 | $536 | $1,708 | $3,618 | $916 | 0.11x |
| A100 | 2 | texas | $15,500 | $1,108 | $2,368 | $4,427 | $2,368 | 0.15x |
| A100 | 2 | mexico | $15,500 | $812 | $1,993 | $3,919 | $1,196 | 0.13x |

`–` = the GPU cannot pay back even at a price of $0 (revenue does not cover electricity, opex and platform within the period).

### Required rental price at today's card prices [E]

Lowest listed $/GPU-hour (base fee, utilization and decline) that pays back the full pilot CAPEX by the target month, compared with the measured median listing price.

| GPU | N | Location | Measured $/GPU-h [M] | Needed @18 mo | Needed @24 mo | Needed @36 mo | Needed @24 / measured |
|---|---|---|---|---|---|---|---|
| RTX 3090 | 1 | texas | $0.17 | $0.85 | $0.70 | $0.55 | 4.0x |
| RTX 3090 | 1 | mexico | $0.17 | $0.90 | $0.74 | $0.59 | 4.3x |
| RTX 3090 | 2 | texas | $0.21 | $0.75 | $0.61 | $0.49 | 2.9x |
| RTX 3090 | 2 | mexico | $0.21 | $0.79 | $0.65 | $0.52 | 3.1x |
| RTX 4090 | 1 | texas | $0.44 | $1.19 | $0.97 | $0.76 | 2.2x |
| RTX 4090 | 1 | mexico | $0.44 | $1.26 | $1.03 | $0.81 | 2.3x |
| RTX 4090 | 2 | texas | $0.45 | $1.09 | $0.89 | $0.70 | 2.0x |
| RTX 4090 | 2 | mexico | $0.45 | $1.15 | $0.95 | $0.75 | 2.1x |
| RTX 5090 | 1 | texas | $0.59 | $1.56 | $1.27 | $0.99 | 2.2x |
| RTX 5090 | 1 | mexico | $0.59 | $1.66 | $1.35 | $1.06 | 2.3x |
| RTX 5090 | 2 | texas | $0.60 | $1.51 | $1.23 | $0.96 | 2.0x |
| RTX 5090 | 2 | mexico | $0.60 | $1.60 | $1.30 | $1.02 | 2.2x |
| RTX PRO 6000 | 1 | texas | $1.42 | $4.10 | $3.29 | $2.49 | 2.3x |
| RTX PRO 6000 | 1 | mexico | $1.42 | $4.32 | $3.47 | $2.64 | 2.4x |
| RTX PRO 6000 | 2 | texas | $1.43 | $4.05 | $3.24 | $2.46 | 2.3x |
| RTX PRO 6000 | 2 | mexico | $1.43 | $4.26 | $3.42 | $2.60 | 2.4x |
| L40S | 1 | texas | $0.67 | $2.33 | $1.87 | $1.43 | 2.8x |
| L40S | 1 | mexico | $0.67 | $2.45 | $1.97 | $1.51 | 2.9x |
| L40S | 2 | texas | $0.68 | $2.27 | $1.82 | $1.39 | 2.7x |
| L40S | 2 | mexico | $0.68 | $2.39 | $1.93 | $1.47 | 2.8x |
| A100 | 1 | texas | $0.80 | $4.01 | $3.21 | $2.42 | 4.0x |
| A100 | 1 | mexico | $0.80 | $4.22 | $3.38 | $2.55 | 4.2x |
| A100 | 2 | texas | $0.80 | $3.96 | $3.16 | $2.38 | 3.9x |
| A100 | 2 | mexico | $0.80 | $4.16 | $3.33 | $2.51 | 4.2x |

## 4. Sensitivities (Texas, pre-tax payback months / max price @24 mo) [E]

Each row changes one input from the base case.

### RTX 3090

| Case | 1 GPU payback | 2 GPU payback | 1 GPU max $/card @24 | 2 GPU max $/card @24 |
|---|---|---|---|---|
| Base | >120 | >120 | – | – |
| Fee 0% | >120 | >120 | – | – |
| Fee 10% | >120 | >120 | – | – |
| Fee 15% | >120 | >120 | – | – |
| Fee 25% | >120 | >120 | – | – |
| Utilization 30% | >120 | >120 | – | – |
| Utilization 45% | >120 | >120 | – | – |
| Utilization 60% | >120 | >120 | – | – |
| Utilization 75% | >120 | >120 | – | – |
| Utilization 90% | >120 | >120 | – | – |
| Hardware price -20% | >120 | >120 | – | – |
| Hardware price +20% | >120 | >120 | – | – |
| Rental price decline 0%/yr | >120 | 96 | – | – |
| Rental price decline 15%/yr | >120 | >120 | – | – |
| Rental price decline 30%/yr | >120 | >120 | – | – |
| Rental price decline 45%/yr | >120 | >120 | – | – |
| Rental price -25% today | >120 | >120 | – | – |
| Dedicated internet line | >120 | >120 | – | – |
| RAM $15/GB | >120 | >120 | – | – |
| RAM $45/GB | >120 | >120 | – | – |
| Reuse existing PC (RAM top-up only) | >120 | >120 | $501 | $549 |

### RTX 4090

| Case | 1 GPU payback | 2 GPU payback | 1 GPU max $/card @24 | 2 GPU max $/card @24 |
|---|---|---|---|---|
| Base | >120 | >120 | – | $518 |
| Fee 0% | 73 | 50 | $835 | $1,467 |
| Fee 10% | >120 | 71 | $466 | $1,087 |
| Fee 15% | >120 | >120 | $281 | $898 |
| Fee 25% | >120 | >120 | – | $518 |
| Utilization 30% | >120 | >120 | – | – |
| Utilization 45% | >120 | >120 | – | – |
| Utilization 60% | >120 | >120 | – | $518 |
| Utilization 75% | >120 | 71 | $487 | $1,116 |
| Utilization 90% | 61 | 44 | $1,062 | $1,714 |
| Hardware price -20% | >120 | >120 | – | $518 |
| Hardware price +20% | >120 | >120 | – | $518 |
| Rental price decline 0%/yr | 57 | 48 | $365 | $983 |
| Rental price decline 15%/yr | >120 | >120 | – | $518 |
| Rental price decline 30%/yr | >120 | >120 | – | $74 |
| Rental price decline 45%/yr | >120 | >120 | – | – |
| Rental price -25% today | >120 | >120 | – | – |
| Dedicated internet line | >120 | >120 | – | – |
| RAM $15/GB | >120 | >120 | $392 | $878 |
| RAM $45/GB | >120 | >120 | – | $158 |
| Reuse existing PC (RAM top-up only) | 52 | 54 | $2,072 | $1,948 |

### RTX 5090

| Case | 1 GPU payback | 2 GPU payback | 1 GPU max $/card @24 | 2 GPU max $/card @24 |
|---|---|---|---|---|
| Base | >120 | >120 | $704 | $1,071 |
| Fee 0% | 64 | 53 | $1,934 | $2,327 |
| Fee 10% | >120 | 78 | $1,442 | $1,825 |
| Fee 15% | >120 | >120 | $1,196 | $1,573 |
| Fee 25% | >120 | >120 | $704 | $1,071 |
| Utilization 30% | >120 | >120 | – | – |
| Utilization 45% | >120 | >120 | – | $268 |
| Utilization 60% | >120 | >120 | $704 | $1,071 |
| Utilization 75% | >120 | 79 | $1,482 | $1,873 |
| Utilization 90% | 54 | 46 | $2,261 | $2,675 |
| Hardware price -20% | >120 | >120 | $704 | $1,071 |
| Hardware price +20% | >120 | >120 | $704 | $1,071 |
| Rental price decline 0%/yr | 55 | 50 | $1,307 | $1,687 |
| Rental price decline 15%/yr | >120 | >120 | $704 | $1,071 |
| Rental price decline 30%/yr | >120 | >120 | $128 | $483 |
| Rental price decline 45%/yr | >120 | >120 | – | – |
| Rental price -25% today | >120 | >120 | – | $128 |
| Dedicated internet line | >120 | >120 | – | – |
| RAM $15/GB | >120 | >120 | $1,184 | $1,551 |
| RAM $45/GB | >120 | >120 | $224 | $591 |
| Reuse existing PC (RAM top-up only) | 69 | 88 | $2,864 | $2,501 |

### RTX PRO 6000

| Case | 1 GPU payback | 2 GPU payback | 1 GPU max $/card @24 | 2 GPU max $/card @24 |
|---|---|---|---|---|
| Base | >120 | >120 | $4,036 | $4,371 |
| Fee 0% | 62 | 59 | $7,009 | $7,359 |
| Fee 10% | 86 | 79 | $5,820 | $6,164 |
| Fee 15% | >120 | 107 | $5,225 | $5,566 |
| Fee 25% | >120 | >120 | $4,036 | $4,371 |
| Utilization 30% | >120 | >120 | – | $159 |
| Utilization 45% | >120 | >120 | $1,945 | $2,265 |
| Utilization 60% | >120 | >120 | $4,036 | $4,371 |
| Utilization 75% | 78 | 73 | $6,127 | $6,477 |
| Utilization 90% | 50 | 48 | $8,217 | $8,583 |
| Hardware price -20% | 104 | 88 | $4,036 | $4,371 |
| Hardware price +20% | >120 | >120 | $4,036 | $4,371 |
| Rental price decline 0%/yr | 55 | 53 | $5,493 | $5,836 |
| Rental price decline 15%/yr | >120 | >120 | $4,036 | $4,371 |
| Rental price decline 30%/yr | >120 | >120 | $2,646 | $2,974 |
| Rental price decline 45%/yr | >120 | >120 | $1,322 | $1,643 |
| Rental price -25% today | >120 | >120 | $1,806 | $2,130 |
| Dedicated internet line | >120 | >120 | $703 | $2,704 |
| RAM $15/GB | >120 | >120 | $5,476 | $5,811 |
| RAM $45/GB | >120 | >120 | $2,596 | $2,931 |
| Reuse existing PC (RAM top-up only) | >120 | >120 | $6,196 | $5,801 |

### L40S

| Case | 1 GPU payback | 2 GPU payback | 1 GPU max $/card @24 | 2 GPU max $/card @24 |
|---|---|---|---|---|
| Base | >120 | >120 | $979 | $1,326 |
| Fee 0% | >120 | >120 | $2,383 | $2,750 |
| Fee 10% | >120 | >120 | $1,821 | $2,180 |
| Fee 15% | >120 | >120 | $1,541 | $1,895 |
| Fee 25% | >120 | >120 | $979 | $1,326 |
| Utilization 30% | >120 | >120 | – | – |
| Utilization 45% | >120 | >120 | $22 | $351 |
| Utilization 60% | >120 | >120 | $979 | $1,326 |
| Utilization 75% | >120 | >120 | $1,936 | $2,301 |
| Utilization 90% | >120 | 80 | $2,893 | $3,276 |
| Hardware price -20% | >120 | >120 | $979 | $1,326 |
| Hardware price +20% | >120 | >120 | $979 | $1,326 |
| Rental price decline 0%/yr | 72 | 68 | $1,667 | $2,024 |
| Rental price decline 15%/yr | >120 | >120 | $979 | $1,326 |
| Rental price decline 30%/yr | >120 | >120 | $323 | $660 |
| Rental price decline 45%/yr | >120 | >120 | – | $26 |
| Rental price -25% today | >120 | >120 | – | $258 |
| Dedicated internet line | >120 | >120 | – | – |
| RAM $15/GB | >120 | >120 | $1,699 | $2,046 |
| RAM $45/GB | >120 | >120 | $259 | $606 |
| Reuse existing PC (RAM top-up only) | >120 | >120 | $3,139 | $2,756 |

### A100

| Case | 1 GPU payback | 2 GPU payback | 1 GPU max $/card @24 | 2 GPU max $/card @24 |
|---|---|---|---|---|
| Base | >120 | >120 | $410 | $693 |
| Fee 0% | >120 | >120 | $2,088 | $2,368 |
| Fee 10% | >120 | >120 | $1,417 | $1,698 |
| Fee 15% | >120 | >120 | $1,081 | $1,363 |
| Fee 25% | >120 | >120 | $410 | $693 |
| Utilization 30% | >120 | >120 | – | – |
| Utilization 45% | >120 | >120 | – | – |
| Utilization 60% | >120 | >120 | $410 | $693 |
| Utilization 75% | >120 | >120 | $1,583 | $1,867 |
| Utilization 90% | >120 | >120 | $2,755 | $3,042 |
| Hardware price -20% | >120 | >120 | $410 | $693 |
| Hardware price +20% | >120 | >120 | $410 | $693 |
| Rental price decline 0%/yr | 113 | 110 | $1,233 | $1,514 |
| Rental price decline 15%/yr | >120 | >120 | $410 | $693 |
| Rental price decline 30%/yr | >120 | >120 | – | – |
| Rental price decline 45%/yr | >120 | >120 | – | – |
| Rental price -25% today | >120 | >120 | – | – |
| Dedicated internet line | >120 | >120 | – | – |
| RAM $15/GB | >120 | >120 | $1,850 | $2,133 |
| RAM $45/GB | >120 | >120 | – | – |
| Reuse existing PC (RAM top-up only) | >120 | >120 | $2,570 | $2,123 |

## 5. Two-way grid: fee x utilization, 1 GPU in Texas (pre-tax payback months) [E]

**RTX 3090** ($0.17/GPU-h, card $1,625)

| Fee \ Util | 30% | 45% | 60% | 75% | 90% |
|---|---|---|---|---|---|
| 0% | >120 | >120 | >120 | >120 | >120 |
| 10% | >120 | >120 | >120 | >120 | >120 |
| 15% | >120 | >120 | >120 | >120 | >120 |
| 25% | >120 | >120 | >120 | >120 | >120 |

**RTX 4090** ($0.44/GPU-h, card $3,250)

| Fee \ Util | 30% | 45% | 60% | 75% | 90% |
|---|---|---|---|---|---|
| 0% | >120 | >120 | 73 | 41 | 31 |
| 10% | >120 | >120 | >120 | 54 | 37 |
| 15% | >120 | >120 | >120 | 66 | 42 |
| 25% | >120 | >120 | >120 | >120 | 61 |

**RTX 5090** ($0.59/GPU-h, card $5,000)

| Fee \ Util | 30% | 45% | 60% | 75% | 90% |
|---|---|---|---|---|---|
| 0% | >120 | >120 | 64 | 39 | 29 |
| 10% | >120 | >120 | >120 | 50 | 35 |
| 15% | >120 | >120 | >120 | 59 | 40 |
| 25% | >120 | >120 | >120 | >120 | 54 |

**RTX PRO 6000** ($1.42/GPU-h, card $15,750)

| Fee \ Util | 30% | 45% | 60% | 75% | 90% |
|---|---|---|---|---|---|
| 0% | >120 | >120 | 62 | 40 | 31 |
| 10% | >120 | >120 | 86 | 49 | 36 |
| 15% | >120 | >120 | >120 | 55 | 40 |
| 25% | >120 | >120 | >120 | 78 | 50 |

**L40S** ($0.67/GPU-h, card $8,500)

| Fee \ Util | 30% | 45% | 60% | 75% | 90% |
|---|---|---|---|---|---|
| 0% | >120 | >120 | >120 | 61 | 42 |
| 10% | >120 | >120 | >120 | 89 | 52 |
| 15% | >120 | >120 | >120 | >120 | 60 |
| 25% | >120 | >120 | >120 | >120 | >120 |

**A100** ($0.80/GPU-h, card $15,500)

| Fee \ Util | 30% | 45% | 60% | 75% | 90% |
|---|---|---|---|---|---|
| 0% | >120 | >120 | >120 | >120 | 108 |
| 10% | >120 | >120 | >120 | >120 | >120 |
| 15% | >120 | >120 | >120 | >120 | >120 |
| 25% | >120 | >120 | >120 | >120 | >120 |

## 6. Not captured

- Occupancy for a NEW unverified host (likely below market average until reliability > 90% and verification; Vast reports no expected ramp).
- Payout timing (weekly, first payout up to ~2 weeks), card failures, warranty (used cards have little), downtime penalties, storage/bandwidth income (small), owner's time.
- Whether the listed price equals what renters pay or what hosts receive (fee uncertainty above).
