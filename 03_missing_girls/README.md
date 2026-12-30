# 03 — Excess Missing Girls (0–6) & Multi-Level Targeting

## TL;DR
- Testing every unit against a conservative biological ceiling of **935 girls per 1,000 boys** (107 boys/100 girls) at **Benjamini–Hochberg FDR < 1%**:
  - **Subdistrict / Block (5,989)**: **1,100 blocks (18.4%)** are statistically abnormal; **just 217 blocks (3.6% of India)** hold **50% of all 2.49M confirmed missing girls**.
  - **District (640)**: **273 districts (42.7%)** are flagged; **66 districts (10.3%)** hold **50% of 2.77M** confirmed missing girls.
  - **Village (589k)**: Only **208 villages (0.04%)** individually pass FDR < 1% (underpowered at $N \approx 200$ children), and raw clipped sums (`4.32M`) are inflated by +1.2M of binomial coin-flip noise. **Target sex ratio at the Block level, not the village level.**
- **Where they are (population-weighted headcount in flagged blocks)**: **UP** (685.6k, 27.5%, 85 of top 217), **Maharashtra** (375.8k, **15.1%**, 24 blocks, 47.6% of MH blocks flagged), **Rajasthan** (317.5k, 12.7%), **Gujarat** (219.4k, 8.8%), **Haryana** (214.7k, 8.6%, **95.9% flagged**), **Punjab** (175.3k, 7.0%, **97.4% flagged**). *Bihar: just 2.5% (1 of 217).*

![Multi-Level Targeting Leverage](figs/multilevel_skew.png)

## Run
```bash
PYTHONPATH=. python3 03_missing_girls/analyze.py
```
