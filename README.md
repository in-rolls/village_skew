# Spatial Skew in India (SHRUG 2.0)

How concentrated are India's rural population, female illiteracy, missing girls, marginalized groups, and public-goods deficits across **villages (~589k)**, **subdistricts/blocks (~6k)**, and **districts (640)**—and what does that imply for where to focus field outreach and policy?

*(Originated from Prashant Kishor's observation on India's ~600k villages in [gist #15](https://gist.github.com/soodoku/9df5b06a3865c4dfa7880cfeae38c0fb), expanded across SHRUG 2.0: 1991–2011 Census PCA, 2011 Village Directory, 2012 SECC Rural, and 2020 Mission Antyodaya.)*

## TL;DRs

1. **Population skew is real, but mostly *between* states.** Nationally, **13.2% of rural villages (77,669)** hold 50% of rural India (Gini `0.577`), and the top 50,000 hold **40.6%**. Yet almost every large state has a *lower* Gini than India as a whole because states define villages at wildly different scales (Kerala averages ~20k/village vs. Bihar ~2.4k vs. Uttarakhand ~485). Inside **Bihar**, **5,893 villages (15.1%)** hold half of rural Bihar; inside **UP**, it takes **18,294 (18.7%)**; inside **Uttarakhand**, just **1,085 (6.9%)**.
2. **Targeting by total population has a massive blind spot for Scheduled Tribes and "villages on fire."** Visiting the top 50k villages by total population captures 41.4% of landless households and 37.9% of SCs—but **only 19.3% of STs** (a **42.8 pp miss** vs. STs' own top 50k villages, which hold **62.1%**) and **only 22.3%** of illiterate women in severe-illiteracy villages (`< 30%` 7+ female literacy).
3. **Acute female illiteracy ("villages on fire") is compact.** Across 589k rural villages, 150.7M women (age 7+) were illiterate in 2011. Zooming in on severe villages (`< 30%` 7+ female literacy, $\ge 50$ adult women): **31,115 villages** hold 8.96M illiterate women, and **just 5,015 villages (<1% of India)** hold half of them (4.5M).
4. **Missing girls (0–6) are hyper-concentrated at the *Block* level — and concentrated in the Northwest & West (including Maharashtra #2, NOT Bihar).** Testing every unit against a conservative biological ceiling of 935 girls per 1,000 boys (`107` boys/100 girls) at **Benjamini–Hochberg FDR < 1%**: **1,100 of 5,989 blocks (18.4%)** are statistically undeniable, and **just 217 blocks (3.6% of India)** hold **50% of all 2.49M confirmed missing girls** (**66 of 640 districts = 10.3%** hold 50% of 2.77M). Just **6 states (UP 27.5%, Maharashtra 15.1%, Rajasthan 12.7%, Gujarat 8.8%, Haryana 8.6%, Punjab 7.0%)** account for **80%** of confirmed missing girls; Bihar accounts for only 2.5%. *(At the village level, $N \approx 200$ kids has almost no power after 589k tests, and raw clipped sums are inflated by +1.2M of coin-flip noise—so Block is the right targeting unit.)*
5. **Density vs. village size is a 2.2× land-area tradeoff.** Ranking rural villages by **population density** puts **25% of rural India in 3.8% of rural land area** and **50% in 14.5% of land area** (15.5% for 7+ female illiterates)—less than half the **32.3% of land area** covered by ranking by village size. *Caveat:* Census `pc11_vd_area` measures revenue-village area (including farmland/forests), not the built-up habitation footprint where villagers live.
6. **Public-goods deficits are still Pareto-skewed (Antyodaya 2020).** **185.3M** rural residents lack an all-weather road, yet connecting **just 5,000 villages** reaches **25.2% (46.8M)** of them, and **19,129 villages (12.4%)** cut the road deficit in half.
7. **Village skew has been stable (edging up) for 20 years.** On a balanced panel of 555,385 rural shrids (1991 → 2001 → 2011), top-1% share rose `14.8% → 15.0% → 15.4%` and Gini moved `0.569 → 0.568 → 0.571`.
8. **What's missing (next extension):** Muslim / religion-wise population is not in SHRUG 2.0 PCA; Census 2011 Religion Table C-01 (subdistrict & district level) can be joined next on `pc11_subdistrict_id` / `pc11_district_id`.

---

## Key Tables & Figures

### 1. Multi-Level Targeting Leverage: Village vs. Block vs. District (2011 Census)

| Metric | Village (rural, 589k) | Subdistrict / Block (5,989) | District (640) |
|---|---:|---:|---:|
| **Scheduled Tribes** | 32,093 (**5.4%**, Gini 0.827) | 518 (**8.6%**, Gini 0.726) | 72 (**11.3%**, Gini 0.676) |
| **Excess Missing Girls (0–6)** | 50,401\* (8.6%, Gini 0.749) | **354 (5.9%, Gini 0.797)** | **80 (12.5%, Gini 0.668)** |
| **Scheduled Castes** | 54,731 (9.3%, Gini 0.709) | 787 (13.1%, Gini 0.592) | 125 (19.5%, Gini 0.501) |
| **Total Population** | 77,669 (13.2%, Gini 0.577) | 964 (16.1%, Gini 0.524) | 148 (23.1%, Gini 0.420) |
| **7+ Female Illiterates** | 81,183 (13.8%, Gini 0.573) | 1,092 (18.2%, Gini 0.489) | 142 (22.2%, Gini 0.438) |

*\*Cells show units needed to reach 50% of national total. Village-level excess missing girls are inflated by small-sample binomial noise; use Block/District figures for policy targeting.*

![Targeting Leverage by Administrative Level](figs/multilevel_skew.png)

### 2. Female Illiteracy & "Villages on Fire" (2011 Rural)

| Segment | Villages | Illiterate Women (M) | Share of All Rural | Villages → 50% | Captured in Top 50k Pop | Gini |
|---|---:|---:|---:|---:|---:|---:|
| All 7+ Female Illiterates | 588,978 | 150.75 | 100.0% | 81,183 (13.8%) | 37.1% | 0.573 |
| Acute (`< 40%` 7+ f. lit., $n_f \ge 50$) | 82,056 | 27.45 | 18.2% | 13,470 (16.4%) | **29.5%** | 0.509 |
| Severe (`< 30%` 7+ f. lit., $n_f \ge 50$) | 31,115 | 8.96 | 5.9% | **5,015 (16.1%)** | **22.3%** | 0.508 |

### 3. Density vs. Village-Size Targeting (2011 VD, 573,954 villages, 2.45M km²)

| Strategy | Villages → 50% | % Rural Land Area → 25% | % Rural Land Area → 50% |
|---|---:|---:|---:|
| Rural Pop ranked by **Density** (people/km²) | 179,351 (31.2%) | **3.8%** | **14.5%** |
| Rural Pop ranked by **Village Size** | **76,514 (13.3%)** | 11.5% | 32.3% |
| 7+ Female Illiterates ranked by **Illit. Density** | 185,660 (32.3%) | **4.4%** | **15.5%** |
| 7+ Female Illiterates ranked by **Village Count** | **80,261 (14.0%)** | 13.7% | 34.2% |

### 4. The 50k-Village Targeting Blind Spot & Within-State Skew

![The 50k-Village Targeting Gap](figs/targeting_gap.png)

![Within-State Rural Village Concentration](figs/state_skew_bar.png)

### 5. Public-Goods Deficits (Antyodaya 2020, 521,223 reporting villages)

| Deficit | Villages Lacking | Pop Lacking (M) | % Rural Pop | Top 5k Share | Villages → 50% Deficit | Gini |
|---|---:|---:|---:|---:|---:|---:|
| **No All-Weather Road** | 154,748 | 185.3 | 21.6% | **25.2%** | **19,129** (12.4%) | **0.600** |
| No Broadband | 354,246 | 478.8 | 55.8% | 13.7% | 53,408 (15.1%) | 0.546 |
| No Piped Water (Full) | 389,352 | 603.2 | 70.4% | 13.1% | 56,530 (14.5%) | 0.556 |
| No High School | 426,447 | 544.0 | 63.4% | 11.6% | 67,749 (15.9%) | 0.533 |
| No Bank | 462,810 | 624.6 | 72.9% | 10.6% | 76,058 (16.4%) | 0.525 |
| No ATM | 485,475 | 704.6 | 82.2% | 10.6% | 76,877 (15.8%) | 0.535 |

![Public-Goods Deficit Concentration](figs/public_goods_deficit_skew.png)

### 6. Where the Hotspots Are: Three Different Geographies

Hotspots are **population-weighted (headcount)** after an abnormality filter (FDR < 1% vs. 935/1,000 for sex ratio; `< 30%` for severe female illiteracy; `road == 0` for roads):

- **Confirmed Missing Girls (217 blocks = 50% of 2.49M)**: **UP** (685.6k, 27.5%, 85 blocks), **Maharashtra** (375.8k, 15.1%, 24 blocks, 47.6% of MH blocks flagged), **Rajasthan** (317.5k, 12.7%, 25 blocks), **Gujarat** (219.4k, 8.8%, 9 blocks), **Haryana** (214.7k, 8.6%, 23 blocks, 95.9% flagged), **Punjab** (175.3k, 7.0%, 14 blocks, 97.4% flagged). *Bihar: 2.5% (1 of 217).*
- **Severe Female Illiteracy (`< 30%` 7+ f. lit.; 5,015 villages = 50% of 8.96M)**: **UP** (17.6%, 1,138 vil), **Rajasthan** (16.5%, 857 vil), **Bihar** (14.3%, 838 vil), **MP** (10.3%, 492 vil), **Odisha** (9.8%, 270 vil). *Punjab, Haryana, Maharashtra, Gujarat barely appear.*
- **Road-Unconnected Rural Pop (Antyodaya 2020; 19,129 villages = 50% of 185.3M)**: **UP** (31.7M, 17.1%), **Bihar** (27.9M, 15.1%), **Maharashtra** (17.9M, 9.7%), **West Bengal** (17.9M, 9.6%, 2,140 vil), **Assam** (15.7M, 8.5%).

## Reproduction

Requires [SHRUG 2.0](https://www.devdatalab.org/shrug) zip archives (defaults to `../data/shrug/2.0`):

```bash
make all   # runs analyze_skew.py, analyze_deep_skew.py, make_figures.py, and pytest
make lint  # black, isort, flake8
```
