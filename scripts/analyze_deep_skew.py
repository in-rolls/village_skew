"""Deep skew analysis: female illiteracy, missing girls, multi-level & density.

Outputs four CSV tables to ``results/``:
  1. ``female_illiteracy_skew.csv`` — 7+ female illiteracy & acute (<30%, <40%) villages
  2. ``multilevel_skew_2011.csv`` — Village vs. Subdistrict (Block) vs. District skew
  3. ``missing_girls_skew_2011.csv`` — Child (0-6) sex ratio & excess missing girls
  4. ``density_area_skew_2011.csv`` — Rural population & illiteracy by land area/density
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.analyze_skew import DEFAULT_SHRUG_DIR, gini, read_dta_from_zip, skew_stats

# Natural biological benchmark (~105 boys per 100 girls -> ~952 girls per 1,000 boys)
NATURAL_F_PER_M = 1000.0 / 1050.0


def _level_stats(
    df: pd.DataFrame, col: str, level: str, metric: str
) -> dict[str, object]:
    st = skew_stats(df[col].to_numpy())
    return {
        "level": level,
        "metric": metric,
        "n_units": int(st["n_villages"]),
        "total": st["total"],
        "top_5pct": st["top_5pct"],
        "top_10pct": st["top_10pct"],
        "units_for_50pct": int(st["n_for_50"]),
        "pct_units_for_50pct": st["pct_for_50"],
        "gini": st["gini"],
    }


def _prep_pca(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    f_7plus = np.maximum(out["pc11_pca_tot_f"] - out["pc11_pca_f_06"], 0.0)
    out["f_7plus"] = f_7plus
    out["f_ill_7plus"] = np.maximum(out["pc11_pca_f_ill"] - out["pc11_pca_f_06"], 0.0)
    out["f_lit_rate_7plus"] = np.where(
        f_7plus > 0, out["pc11_pca_f_lit"] / f_7plus, np.nan
    )
    out["missing_girls_06"] = np.maximum(
        0.0, NATURAL_F_PER_M * out["pc11_pca_m_06"] - out["pc11_pca_f_06"]
    )
    out["csr_06"] = np.where(
        out["pc11_pca_m_06"] > 0,
        1000.0 * out["pc11_pca_f_06"] / out["pc11_pca_m_06"],
        np.nan,
    )
    return out


def run_deep_analysis(shrug_dir: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    pca_cols = [
        "pc11_pca_tot_p",
        "pc11_pca_tot_f",
        "pc11_pca_f_06",
        "pc11_pca_m_06",
        "pc11_pca_f_lit",
        "pc11_pca_f_ill",
        "pc11_pca_p_sc",
        "pc11_pca_p_st",
    ]

    # Rural shrid key
    rkey_path = shrug_dir / "shrug-pc-keys-dta" / "pc11r_shrid_key.dta"
    if rkey_path.exists():
        rkey = pd.read_stata(rkey_path, columns=["shrid2", "pc11_state_id"])
    else:
        rkey = read_dta_from_zip(
            shrug_dir,
            "shrug-pc-keys-dta.zip",
            "pc11r_shrid_key.dta",
            ["shrid2", "pc11_state_id"],
        )
    rural_shrids = rkey.drop_duplicates("shrid2")

    # Load Village (rural), Subdistrict (all), District (all)
    vil_raw = read_dta_from_zip(
        shrug_dir,
        "shrug-pca11-dta.zip",
        "pc11_pca_clean_shrid.dta",
        ["shrid2", *pca_cols],
    )
    vil = _prep_pca(rural_shrids.merge(vil_raw, on="shrid2", how="inner"))

    subdist = _prep_pca(
        read_dta_from_zip(
            shrug_dir,
            "shrug-pca11-dta.zip",
            "pc11_pca_clean_pc11subdist.dta",
            ["pc11_subdistrict_id", *pca_cols],
        )
    )
    dist = _prep_pca(
        read_dta_from_zip(
            shrug_dir,
            "shrug-pca11-dta.zip",
            "pc11_pca_clean_pc11dist.dta",
            ["pc11_state_id", "pc11_district_id", *pca_cols],
        )
    )

    # 1. Female illiteracy & "villages on fire" (7+ female literacy < 30% / < 40%)
    top50k_pop_mask = vil.index.isin(vil["pc11_pca_tot_p"].nlargest(50_000).index)
    f_rows = []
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
        in_pop50k = float(
            vil.loc[mask & top50k_pop_mask, "f_ill_7plus"].sum() / tot
            if tot > 0
            else np.nan
        )
        f_rows.append(
            {
                "segment": label,
                "n_villages": int(st["n_villages"]),
                "illiterate_women_m": tot / 1e6,
                "share_of_all_rural_f_ill": tot / float(vil["f_ill_7plus"].sum()),
                "top_10pct_share": st["top_10pct"],
                "villages_for_50pct": int(st["n_for_50"]),
                "pct_villages_for_50pct": st["pct_for_50"],
                "in_top50k_pop_villages": in_pop50k,
                "gini": st["gini"],
            }
        )
    pd.DataFrame(f_rows).to_csv(out_dir / "female_illiteracy_skew.csv", index=False)

    # 2. Multi-level concentration: Village (rural) vs. Subdistrict vs. District
    ml_rows = []
    for metric_label, col in [
        ("Total Population", "pc11_pca_tot_p"),
        ("7+ Female Illiterates", "f_ill_7plus"),
        ("Scheduled Castes", "pc11_pca_p_sc"),
        ("Scheduled Tribes", "pc11_pca_p_st"),
        ("Excess Missing Girls (0-6)", "missing_girls_06"),
    ]:
        ml_rows.append(_level_stats(vil, col, "Village (rural)", metric_label))
        ml_rows.append(_level_stats(subdist, col, "Subdistrict / Block", metric_label))
        ml_rows.append(_level_stats(dist, col, "District", metric_label))
    pd.DataFrame(ml_rows).to_csv(out_dir / "multilevel_skew_2011.csv", index=False)

    # 3. Acute Child Sex Ratio (<850 girls per 1,000 boys) at Block & District levels
    mg_rows = []
    for level_name, frame in [
        ("District (all)", dist),
        ("Subdistrict / Block (all)", subdist),
        ("Village (rural, m_06 >= 50)", vil[vil["pc11_pca_m_06"] >= 50]),
    ]:
        acute = frame[frame["csr_06"] < 850]
        tot_mg = float(frame["missing_girls_06"].sum())
        acute_mg = float(acute["missing_girls_06"].sum())
        st_all = skew_stats(frame["missing_girls_06"].to_numpy())
        mg_rows.append(
            {
                "level": level_name,
                "n_units": len(frame),
                "total_missing_girls_k": tot_mg / 1e3,
                "units_for_50pct_missing": int(st_all["n_for_50"]),
                "pct_units_for_50pct": st_all["pct_for_50"],
                "gini": st_all["gini"],
                "acute_units_csr_lt_850": len(acute),
                "pct_units_csr_lt_850": 100.0 * len(acute) / len(frame),
                "share_missing_in_acute_units": (
                    acute_mg / tot_mg if tot_mg > 0 else np.nan
                ),
            }
        )
    pd.DataFrame(mg_rows).to_csv(out_dir / "missing_girls_skew_2011.csv", index=False)

    # 4. Geographic Area & Population Density Skew (VD 2011)
    vd_area = read_dta_from_zip(
        shrug_dir,
        "shrug-vd11-dta.zip",
        "pc11_vd_clean_shrid.dta",
        ["shrid2", "pc11_vd_area", "pc11_vd_land_non_agri"],
    )
    geo = vil.merge(vd_area, on="shrid2", how="inner")
    geo = geo[(geo["pc11_vd_area"] > 0) & (geo["pc11_pca_tot_p"] > 0)].copy()
    geo["area_sqkm"] = geo["pc11_vd_area"] / 100.0
    geo["density_per_sqkm"] = geo["pc11_pca_tot_p"] / geo["area_sqkm"]
    geo["f_ill_density_per_sqkm"] = geo["f_ill_7plus"] / geo["area_sqkm"]

    dens_rows = []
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
        ("7+ Female Illiterates ranked by Village Count", "f_ill_7plus", "f_ill_7plus"),
    ]:
        s = geo.sort_values(rank_col, ascending=False)
        cum_pop = s[pop_col].cumsum() / s[pop_col].sum()
        cum_area = s["area_sqkm"].cumsum() / s["area_sqkm"].sum()
        idx50 = int(np.searchsorted(cum_pop.to_numpy(), 0.50))
        idx25 = int(np.searchsorted(cum_pop.to_numpy(), 0.25))
        dens_rows.append(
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
    pd.DataFrame(dens_rows).to_csv(out_dir / "density_area_skew_2011.csv", index=False)

    print(f"Wrote 4 deep-skew tables to {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shrug-dir", type=Path, default=DEFAULT_SHRUG_DIR)
    parser.add_argument(
        "--out-dir", type=Path, default=Path(__file__).resolve().parents[1] / "results"
    )
    args = parser.parse_args()
    run_deep_analysis(args.shrug_dir, args.out_dir)


if __name__ == "__main__":
    main()
