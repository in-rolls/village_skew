# 01 — Population Skew, Targeting Blind Spots, and State Decomposition

## TL;DR
- **13.2% of rural villages (77,669 / 588,978)** hold 50% of rural India (Gini `0.577`); the top 50,000 hold **40.6%**.
- **The 50k-village targeting blind spot**: Visiting the top 50k villages by total population captures 41.4% of landless households and 37.9% of SCs—but **only 19.3% of Scheduled Tribes**, a **42.8 pp miss** relative to STs' own top 50k villages (**62.1%**).
- **Most national skew is between-state**: Inside **Bihar**, **5,893 villages (15.1%)** hold half of rural Bihar; inside **Uttarakhand**, **1,085 (6.9%)**; inside **UP**, **18,294 (18.7%)**.
- **20-year balanced panel (`1991 → 2001 → 2011`, 555,385 shrids)**: Top-1% share edged up `14.8% → 15.0% → 15.4%` (Gini `0.569 → 0.568 → 0.571`).

![Targeting Gap](figs/targeting_gap.png)

![Within-State Skew](figs/state_skew_bar.png)

## Run
```bash
PYTHONPATH=. python3 01_population_and_targeting/analyze.py
```
