# 05 — Public-Goods Deficit Skew (Mission Antyodaya 2020)

## TL;DR
- Even conditioning on villages that *lack* a service (521,223 reporting villages), deficits remain heavily Pareto-skewed:
  - **No All-Weather Road**: **185.3M** lacking (21.6%); **5,000 villages** hold **25.2% (46.8M)** and **19,129 villages (12.4%)** hold **50%** (Gini `0.600`).
  - **No Broadband**: **478.8M** lacking (55.8%); **53,408 villages (15.1%)** hold 50%.
  - **No Full Piped Water**: **603.2M** lacking (70.4%); **56,530 villages (14.5%)** hold 50%.
  - **No High School**: **544.0M** lacking (63.4%); **67,749 villages (15.9%)** hold 50%.
- **Top road-deficit states**: **UP** (31.7M, 17.1%), **Bihar** (27.9M, 15.1%), **Maharashtra** (17.9M, 9.7%), **West Bengal** (17.9M, 9.6%, 2,140 of top 19,129 villages), **Assam** (15.7M, 8.5%).

![Public-Goods Deficit Skew](figs/public_goods_deficit_skew.png)

## Run
```bash
PYTHONPATH=. python3 05_public_goods_deficits/analyze.py
```
