# Spatial Skew in India (SHRUG 2.0)

How concentrated are India's rural population, female illiteracy, missing girls, marginalized groups, and public-goods deficits across **villages (~589k)**, **subdistricts/blocks (~6k)**, and **districts (640)**—and where should field outreach and policy focus?

Each finding lives in its own self-contained folder (`analyze.py`, `results/`, `figs/`, `README.md`).

## TL;DRs

1. **[01 — Population & Targeting Blind Spots](01_population_and_targeting/)**: **13.2% of rural villages (77,669)** hold 50% of rural India (top 50k = **40.6%**), mostly driven by *between-state* village-size differences (Bihar: 5,893 villages = 50%; UP: 18,294; Uttarakhand: 1,085). Targeting by total population **misses 42.8 pp of Scheduled Tribes** (19.3% vs. 62.1% in STs' own top 50k).
2. **[02 — Female Illiteracy ("Villages on Fire")](02_female_illiteracy/)**: **5,015 villages (<1% of India)** hold half of the **8.96M** illiterate adult women in severe villages (`< 30%` 7+ female literacy). Population-ranked outreach captures only **22.3%** of them. Hotspots: **UP, Rajasthan, Bihar, MP, Odisha** (68.5%).
3. **[03 — Missing Girls (0–6) & Multi-Level Leverage](03_missing_girls/)**: Against a conservative 935/1,000 biological bound (BH FDR < 1%), **217 of 5,989 blocks (3.6%)** hold **50% of India's 2.49M confirmed missing girls** (66 districts = 10.3%). **6 states = 80%**: **UP (27.5%), Maharashtra (15.1%, #2 in India!), Rajasthan (12.7%), Gujarat (8.8%), Haryana (8.6%, 95.9% of blocks), Punjab (7.0%, 97.4% of blocks)**. *Bihar: 2.5%.* Village-level tests are underpowered; target at the Block level.
4. **[04 — Density vs. Village-Size Tradeoff](04_density_and_area/)**: Ranking by **density** puts **50% of rural India in 14.5% of rural land area** (25% in **3.8%**), less than half the **32.3%** covered by village-size ranking—with the caveat that Census `pc11_vd_area` is revenue-village area, not built-up habitation footprint.
5. **[05 — Public-Goods Deficits (Antyodaya 2020)](05_public_goods_deficits/)**: **185.3M** rural residents lack an all-weather road, yet **5,000 villages** hold **25.2% (46.8M)** and **19,129 (12.4%)** hold **50%**. Hotspots: **UP (17.1%), Bihar (15.1%), Maharashtra (9.7%), West Bengal (9.6%), Assam (8.5%)**.
6. **Planned (`06_religion_muslim/`)**: Census 2011 Religion Table C-01 (subdistrict & district level; not included in SHRUG 2.0 PCA).

## Reproduction

Requires [SHRUG 2.0](https://www.devdatalab.org/shrug) zip archives (defaults to `../data/shrug/2.0`):

```bash
make all   # runs all 5 finding folders + pytest
make lint  # black, isort, flake8
```
