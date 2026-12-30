"""04: Density vs. village-size targeting tradeoff (2011 VD area in hectares)."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from common.shrug import (
    DEFAULT_SHRUG_DIR,
    gini,
    load_rural_shrid_states,
    read_dta_from_zip,
)

HERE = Path(__file__).resolve().parent


def run(shrug_dir: Path) -> None:
    res_dir = HERE / "results"
    res_dir.mkdir(parents=True, exist_ok=True)

    rural_states = load_rural_shrid_states(shrug_dir)
    pca11 = read_dta_from_zip(
        shrug_dir,
        "shrug-pca11-dta.zip",
        "pc11_pca_clean_shrid.dta",
        ["shrid2", "pc11_pca_tot_p", "pc11_pca_f_ill", "pc11_pca_f_06"],
    )
    vd_area = read_dta_from_zip(
        shrug_dir,
        "shrug-vd11-dta.zip",
        "pc11_vd_clean_shrid.dta",
        ["shrid2", "pc11_vd_area"],
    )
    geo = rural_states.merge(pca11, on="shrid2").merge(vd_area, on="shrid2")
    geo = geo[(geo["pc11_vd_area"] > 0) & (geo["pc11_pca_tot_p"] > 0)].copy()
    geo["f_ill_7plus"] = np.maximum(geo["pc11_pca_f_ill"] - geo["pc11_pca_f_06"], 0.0)
    geo["area_sqkm"] = geo["pc11_vd_area"] / 100.0
    geo["density_per_sqkm"] = geo["pc11_pca_tot_p"] / geo["area_sqkm"]
    geo["f_ill_density_per_sqkm"] = geo["f_ill_7plus"] / geo["area_sqkm"]

    rows = []
    for label, pop_col, rank_col in [
        (
            "Rural Pop ranked by Density (people/km^2)",
            "pc11_pca_tot_p",
            "density_per_sqkm",
        ),
        ("Rural Pop ranked by Village Size", "pc11_pca_tot_p", "pc11_pca_tot_p"),
        (
            "7+ Female Illiterates ranked by Illit. Density",
            "f_ill_7plus",
            "f_ill_density_per_sqkm",
        ),
        (
            "7+ Female Illiterates ranked by Village Count",
            "f_ill_7plus",
            "f_ill_7plus",
        ),
    ]:
        s = geo.sort_values(rank_col, ascending=False)
        cum_pop = s[pop_col].cumsum() / s[pop_col].sum()
        cum_area = s["area_sqkm"].cumsum() / s["area_sqkm"].sum()
        idx25 = int(np.searchsorted(cum_pop.to_numpy(), 0.25))
        idx50 = int(np.searchsorted(cum_pop.to_numpy(), 0.50))
        rows.append(
            {
                "strategy": label,
                "n_villages": len(s),
                "total_area_sqkm": float(s["area_sqkm"].sum()),
                "villages_for_50pct": idx50 + 1,
                "pct_villages_for_50pct": 100.0 * (idx50 + 1) / len(s),
                "pct_land_area_for_25pct": 100.0 * float(cum_area.iloc[idx25]),
                "pct_land_area_for_50pct": 100.0 * float(cum_area.iloc[idx50]),
                "density_gini": gini(s["density_per_sqkm"].to_numpy()),
            }
        )
    pd.DataFrame(rows).to_csv(res_dir / "density_area_skew_2011.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shrug-dir", type=Path, default=DEFAULT_SHRUG_DIR)
    args = parser.parse_args()
    run(args.shrug_dir)


if __name__ == "__main__":
    main()
