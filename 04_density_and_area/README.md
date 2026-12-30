# 04 — Density vs. Village-Size Targeting (Land-Area Skew)

## TL;DR
- Across **573,954** rural villages spanning **2.45M km²** (2011 VD):
  - Ranking by **population density** puts **25% of rural India in 3.8% of rural land area** and **50% in 14.5% of land area** (15.5% for 7+ female illiterates), at the cost of visiting 179,351 villages.
  - Ranking by **village size** cuts the village count to **76,514 (13.3%)**, but spans **32.3% of rural land area** (**2.2×** the footprint).
- **Caveat**: `pc11_vd_area` is **revenue-village area** (includes farmland, forests, and wasteland), not the built-up habitation footprint where villagers actually live.

## Run
```bash
PYTHONPATH=. python3 04_density_and_area/analyze.py
```
