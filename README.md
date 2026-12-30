# Spatial Skew in Rural India (SHRUG 2.0)

How concentrated are India's rural population, marginalized groups, and public-goods deficits across its ~600,000 villages—and what does that imply for field outreach and policy targeting?

Inspired by Prashant Kishor's observation that a small fraction of India's ~600k villages hold a large share of rural India (originally sketched in [gist #15](https://gist.github.com/soodoku/9df5b06a3865c4dfa7880cfeae38c0fb)), this repository audits spatial skew across four SHRUG 2.0 modules: 1991–2011 Population Census PCA, 2012 SECC Rural, and 2020 Mission Antyodaya.

## Headline Findings

### 1. Concentration Across Outcomes (2011–2020)

| Outcome | Villages | Top 1% | Top 5% | Top 10% | Top 50k | % Vil → 50% | Gini |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rural Pop (2011 PCA) | 588,978 | 15.4% | 31.5% | 43.9% | 40.6% | 13.2% | 0.577 |
| Rural Pop (2020 Antyodaya) | 521,223 | 11.5% | 28.6% | 41.5% | 40.6% | 14.4% | 0.557 |
| Scheduled Castes (2011) | 588,978 | 15.8% | 36.3% | 51.9% | 47.8% | 9.3% | 0.709 |
| **Scheduled Tribes (2011)** | 588,978 | **19.3%** | **47.8%** | **66.9%** | **62.1%** | **5.4%** | **0.827** |
| Ag. Laborers (2011) | 588,978 | 14.4% | 37.9% | 54.5% | 50.2% | 8.4% | 0.726 |
| Non-Farm HHs (2020 Antyodaya) | 521,223 | 18.6% | 42.2% | 57.5% | 56.5% | 7.2% | 0.724 |
| Landless HHs (2012 SECC) | 564,075 | 13.4% | 34.6% | 49.5% | 46.6% | 10.2% | 0.654 |
| Illiterate Pop (2011) | 588,978 | 13.1% | 30.2% | 43.3% | 39.8% | 13.3% | 0.578 |

### 2. The 50k-Village Targeting Blind Spot
Visiting the **top 50,000 villages ranked by total population** captures 40.6% of rural India, 41.4% of landless households, and 37.9% of SCs—but **only 19.3% of Scheduled Tribes**, a **42.8 percentage-point miss** relative to STs' own top 50,000 villages (62.1%).

![The 50k-Village Targeting Gap](figs/targeting_gap.png)

### 3. Much of National Skew Is Between-State
The all-India Gini (**0.577**) exceeds almost every large state's own Gini because states define villages at vastly different administrative scales (Kerala averages ~20k/village, Bihar ~2.4k, Odisha ~737, Uttarakhand ~485). Inside **Bihar**, **5,893 villages (15.1%)** hold half of rural Bihar (92.9M); inside **Uttarakhand**, just **1,085 villages (6.9%)** hold half; inside **Uttar Pradesh**, it takes **18,294 villages (18.7%)**.

![Within-State Rural Village Concentration](figs/state_skew_bar.png)

### 4. Public-Goods Deficits Remain Heavily Skewed (Antyodaya 2020)
Even conditioning on villages that *lack* a service, underserved residents remain concentrated in a manageable subset of large villages:

| Deficit (Antyodaya 2020) | Villages Lacking | Pop Lacking (M) | % Rural Pop Lacking | Top 5k Share | Villages → 50% Deficit | Gini |
|---|---:|---:|---:|---:|---:|---:|
| **No All-Weather Road** | 154,748 | 185.3 | 21.6% | **25.2%** | **19,129** (12.4%) | **0.600** |
| No Broadband | 354,246 | 478.8 | 55.8% | 13.7% | 53,408 (15.1%) | 0.546 |
| No Piped Water (Full) | 389,352 | 603.2 | 70.4% | 13.1% | 56,530 (14.5%) | 0.556 |
| No High School | 426,447 | 544.0 | 63.4% | 11.6% | 67,749 (15.9%) | 0.533 |
| No Bank | 462,810 | 624.6 | 72.9% | 10.6% | 76,058 (16.4%) | 0.525 |
| No ATM | 485,475 | 704.6 | 82.2% | 10.6% | 76,877 (15.8%) | 0.535 |

Connecting just **5,000** road-unconnected villages reaches **25.2% (46.8M people)** of India's road-unconnected rural population; **19,129** villages cut the deficit in half.

![Public-Goods Deficit Concentration](figs/public_goods_deficit_skew.png)

### 5. Twenty-Year Stability (1991 → 2001 → 2011 Balanced Rural Panel)
Across the **555,385** rural shrids observed in all three censuses, rural population grew from 613.9M to 858.5M while top-tail concentration edged slightly upward:

| Year | Balanced Villages | Total Pop (M) | Top 1% | Top 10% | Top 50k | Gini |
|---:|---:|---:|---:|---:|---:|---:|
| 1991 | 555,385 | 613.9 | 14.8% | 43.3% | 41.1% | 0.569 |
| 2001 | 555,385 | 731.9 | 15.0% | 43.3% | 41.1% | 0.568 |
| 2011 | 555,385 | 858.5 | 15.4% | 43.6% | 41.5% | 0.571 |

## Reproduction

Requires [SHRUG 2.0](https://www.devdatalab.org/shrug) zip archives (defaults to `../data/shrug/2.0`):

```bash
make all   # runs scripts/analyze_skew.py, scripts/make_figures.py, and pytest
make lint  # black, isort, flake8
```
