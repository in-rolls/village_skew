"""02: 7+ female illiteracy and 'villages on fire' (<30%, <40% literacy)."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from common.shrug import (
    ALL_STATES,
    DEFAULT_SHRUG_DIR,
    load_rural_shrid_states,
    read_dta_from_zip,
    skew_stats,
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
        [
            "shrid2",
            "pc11_pca_tot_p",
            "pc11_pca_tot_f",
            "pc11_pca_f_06",
            "pc11_pca_f_lit",
            "pc11_pca_f_ill",
        ],
    )
    vil = rural_states.merge(pca11, on="shrid2", how="inner")
    vil["f_7plus"] = np.maximum(vil["pc11_pca_tot_f"] - vil["pc11_pca_f_06"], 0.0)
    vil["f_ill_7plus"] = np.maximum(vil["pc11_pca_f_ill"] - vil["pc11_pca_f_06"], 0.0)
    vil["f_lit_rate_7plus"] = np.where(
        vil["f_7plus"] > 0, vil["pc11_pca_f_lit"] / vil["f_7plus"], np.nan
    )
    vil["state"] = vil["pc11_state_id"].map(ALL_STATES).fillna(vil["pc11_state_id"])

    top50k_pop_mask = vil.index.isin(vil["pc11_pca_tot_p"].nlargest(50_000).index)
    rows = []
    for label, mask in [
        ("All 7+ Female Illiterates (rural)", vil["f_ill_7plus"] >= 0),
        (
            "7+ Female Illiterates in Acute Villages (<40% f. lit.)",
            (vil["f_7plus"] >= 50) & (vil["f_lit_rate_7plus"] < 0.40),
        ),
        (
            "7+ Female Illiterates in Severe Villages (<30% f. lit.)",
            (vil["f_7plus"] >= 50) & (vil["f_lit_rate_7plus"] < 0.30),
        ),
    ]:
        sub = vil.loc[mask]
        st = skew_stats(sub["f_ill_7plus"].to_numpy())
        tot = st["total"]
        in_pop = float(vil.loc[mask & top50k_pop_mask, "f_ill_7plus"].sum() / tot)
        rows.append(
            {
                "segment": label,
                "n_villages": int(st["n_units"]),
                "illiterate_women_m": tot / 1e6,
                "share_of_all_rural_f_ill": tot / float(vil["f_ill_7plus"].sum()),
                "top_10pct_share": st["top_10pct"],
                "villages_for_50pct": int(st["n_for_50"]),
                "pct_villages_for_50pct": st["pct_for_50"],
                "in_top50k_pop_villages": in_pop,
                "gini": st["gini"],
            }
        )
    pd.DataFrame(rows).to_csv(res_dir / "female_illiteracy_skew.csv", index=False)

    sev = vil[(vil["f_7plus"] >= 50) & (vil["f_lit_rate_7plus"] < 0.30)].sort_values(
        "f_ill_7plus", ascending=False
    )
    n50_sev = int(skew_stats(sev["f_ill_7plus"].to_numpy())["n_for_50"])
    top_sev = sev.iloc[:n50_sev]
    gs = (
        sev.groupby("state")
        .agg(
            severe_villages=("f_ill_7plus", "size"),
            illiterate_women_k=("f_ill_7plus", lambda x: float(x.sum() / 1e3)),
        )
        .reset_index()
    )
    top_c = top_sev.groupby("state").size().rename("in_top50pct_villages")
    gs = gs.merge(top_c, on="state", how="left")
    gs["in_top50pct_villages"] = gs["in_top50pct_villages"].fillna(0).astype(int)
    gs["share_severe_women"] = (
        100.0 * gs["illiterate_women_k"] / gs["illiterate_women_k"].sum()
    )
    gs.sort_values("illiterate_women_k", ascending=False).to_csv(
        res_dir / "state_hotspots_female_illiteracy.csv", index=False
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shrug-dir", type=Path, default=DEFAULT_SHRUG_DIR)
    args = parser.parse_args()
    run(args.shrug_dir)


if __name__ == "__main__":
    main()
