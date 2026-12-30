"""Compute rural village concentration (skew) across SHRUG 2.0 datasets.

Outputs five CSV tables to ``results/``:
  1. ``national_outcomes_skew.csv`` — concentration across demographic/economic outcomes
  2. ``targeting_overlap.csv`` — capture in top-50k pop villages vs. own top-50k
  3. ``state_skew_2011.csv`` — state-level rural population skew (2011 Census)
  4. ``decade_trend_1991_2011.csv`` — 1991 -> 2001 -> 2011 balanced & unbalanced panels
  5. ``public_goods_deficit_skew_2020.csv`` — underserved rural pop (Antyodaya 2020)
"""

from __future__ import annotations

import argparse
import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

DEFAULT_SHRUG_DIR = Path(__file__).resolve().parents[2] / "data" / "shrug" / "2.0"

STATE_NAMES: dict[str, str] = {
    "01": "Jammu & Kashmir",
    "02": "Himachal Pradesh",
    "03": "Punjab",
    "05": "Uttarakhand",
    "06": "Haryana",
    "08": "Rajasthan",
    "09": "Uttar Pradesh",
    "10": "Bihar",
    "18": "Assam",
    "19": "West Bengal",
    "20": "Jharkhand",
    "21": "Odisha",
    "22": "Chhattisgarh",
    "23": "Madhya Pradesh",
    "24": "Gujarat",
    "27": "Maharashtra",
    "28": "Andhra Pradesh (undiv.)",
    "29": "Karnataka",
    "32": "Kerala",
    "33": "Tamil Nadu",
}


def read_dta_from_zip(
    shrug_dir: Path, zip_name: str, member: str, columns: list[str]
) -> pd.DataFrame:
    """Read selected columns of a Stata file directly from a SHRUG zip archive."""
    with zipfile.ZipFile(shrug_dir / zip_name) as zf:
        with zf.open(member) as fh:
            buf = io.BytesIO(fh.read())
    return pd.read_stata(buf, columns=columns)


def gini(values: np.ndarray) -> float:
    """Compute the Gini coefficient of a non-negative 1-D array."""
    x = np.asarray(values, dtype=float)
    x = np.sort(x[~np.isnan(x) & (x >= 0)])
    n = len(x)
    total = float(x.sum())
    if n == 0 or total == 0.0:
        return float("nan")
    idx = np.arange(1, n + 1, dtype=float)
    return float((2.0 * np.sum(idx * x)) / (n * total) - (n + 1.0) / n)


def skew_stats(values: np.ndarray) -> dict[str, float]:
    """Summarize top-tail concentration and Gini for a non-negative village vector."""
    v = np.asarray(values, dtype=float)
    v = v[~np.isnan(v) & (v >= 0)]
    s = np.sort(v)[::-1]
    n = len(s)
    total = float(s.sum())
    if n == 0 or total == 0.0:
        return {
            "n_villages": 0,
            "total": 0.0,
            "top_1pct": float("nan"),
            "top_5pct": float("nan"),
            "top_10pct": float("nan"),
            "top_50k": float("nan"),
            "n_for_50": 0,
            "pct_for_50": float("nan"),
            "gini": float("nan"),
        }
    csum = np.cumsum(s) / total
    n_for_50 = int(np.searchsorted(csum, 0.50) + 1)
    return {
        "n_villages": n,
        "total": total,
        "top_1pct": float(s[: max(1, round(0.01 * n))].sum() / total),
        "top_5pct": float(s[: max(1, round(0.05 * n))].sum() / total),
        "top_10pct": float(s[: max(1, round(0.10 * n))].sum() / total),
        "top_50k": float(s[: min(50_000, n)].sum() / total),
        "n_for_50": n_for_50,
        "pct_for_50": 100.0 * n_for_50 / n,
        "gini": gini(s),
    }


def run_analysis(shrug_dir: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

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
    rural_states = rkey.drop_duplicates("shrid2")

    pca11 = read_dta_from_zip(
        shrug_dir,
        "shrug-pca11-dta.zip",
        "pc11_pca_clean_shrid.dta",
        [
            "shrid2",
            "pc11_pca_tot_p",
            "pc11_pca_p_sc",
            "pc11_pca_p_st",
            "pc11_pca_p_ill",
            "pc11_pca_main_cl_p",
            "pc11_pca_main_al_p",
        ],
    )
    df = rural_states.merge(pca11, on="shrid2", how="inner")

    secc = read_dta_from_zip(
        shrug_dir,
        "shrug-secc-mord-rural-dta.zip",
        "secc_rural_shrid.dta",
        ["shrid2", "secc_hh", "land_own_share"],
    )
    secc["landless_hh"] = secc["secc_hh"] * (1.0 - secc["land_own_share"])
    df = df.merge(secc[["shrid2", "secc_hh", "landless_hh"]], on="shrid2", how="left")

    ant_cols = [
        "shrid2",
        "total_population",
        "total_hhd_engaged_in_farm_activi",
        "total_hhd_engaged_in_non_farm_ac",
        "is_village_connected_to_all_weat",
        "piped_water_fully_covered",
        "is_bank_available",
        "is_atm_available",
        "is_broadband_available",
        "availability_of_high_school",
    ]
    ant = read_dta_from_zip(
        shrug_dir, "shrug-antyodaya-dta.zip", "antyodaya_shrid.dta", ant_cols
    )
    df = df.merge(ant, on="shrid2", how="left")

    # 1. National concentration across outcomes
    outcome_specs = [
        ("Rural Pop (2011 PCA)", "pc11_pca_tot_p"),
        ("Rural Pop (2020 Antyodaya)", "total_population"),
        ("Scheduled Castes (2011)", "pc11_pca_p_sc"),
        ("Scheduled Tribes (2011)", "pc11_pca_p_st"),
        ("Illiterate Pop (2011)", "pc11_pca_p_ill"),
        ("Ag. Laborers (2011)", "pc11_pca_main_al_p"),
        ("Cultivators (2011)", "pc11_pca_main_cl_p"),
        ("Landless HHs (2012 SECC)", "landless_hh"),
        ("Farm HHs (2020 Antyodaya)", "total_hhd_engaged_in_farm_activi"),
        ("Non-Farm HHs (2020 Antyodaya)", "total_hhd_engaged_in_non_farm_ac"),
    ]
    national_rows = []
    for label, col in outcome_specs:
        st = skew_stats(df[col].to_numpy())
        national_rows.append({"outcome": label, "column": col, **st})
    pd.DataFrame(national_rows).to_csv(
        out_dir / "national_outcomes_skew.csv", index=False
    )

    # 2. Targeting overlap: top 50k villages by 2011 total pop vs. own top 50k
    top50k_idx = df["pc11_pca_tot_p"].nlargest(50_000).index
    top50k_mask = df.index.isin(top50k_idx)
    overlap_rows = []
    for label, col in outcome_specs:
        valid = df[col].notna() & (df[col] >= 0)
        tot = float(df.loc[valid, col].sum())
        in_pop50k = float(df.loc[valid & top50k_mask, col].sum() / tot)
        in_own50k = skew_stats(df[col].to_numpy())["top_50k"]
        overlap_rows.append(
            {
                "group": label,
                "in_top50k_pop": in_pop50k,
                "in_own_top50k": in_own50k,
                "miss_pp": 100.0 * (in_own50k - in_pop50k),
            }
        )
    pd.DataFrame(overlap_rows).to_csv(out_dir / "targeting_overlap.csv", index=False)

    # 3. State-by-state rural village population skew (2011 PCA)
    state_rows = []
    for sid, sname in STATE_NAMES.items():
        sub = df.loc[df["pc11_state_id"] == sid, "pc11_pca_tot_p"].to_numpy()
        if len(sub) == 0:
            continue
        st = skew_stats(sub)
        state_rows.append({"state_id": sid, "state": sname, **st})
    state_df = pd.DataFrame(state_rows).sort_values("total", ascending=False)
    state_df.to_csv(out_dir / "state_skew_2011.csv", index=False)

    # 4. Three-decade balanced rural panel (1991 -> 2001 -> 2011)
    pca91 = read_dta_from_zip(
        shrug_dir,
        "shrug-pca91-dta.zip",
        "pc91_pca_clean_shrid.dta",
        ["shrid2", "pc91_pca_tot_p"],
    )
    pca01 = read_dta_from_zip(
        shrug_dir,
        "shrug-pca01-dta.zip",
        "pc01_pca_clean_shrid.dta",
        ["shrid2", "pc01_pca_tot_p"],
    )
    panel = (
        rural_states[["shrid2"]]
        .merge(pca91, on="shrid2", how="inner")
        .merge(pca01, on="shrid2", how="inner")
        .merge(pca11[["shrid2", "pc11_pca_tot_p"]], on="shrid2", how="inner")
    )
    panel = panel[
        (panel["pc91_pca_tot_p"] > 0)
        & (panel["pc01_pca_tot_p"] > 0)
        & (panel["pc11_pca_tot_p"] > 0)
    ]
    trend_rows = []
    for year, col in [
        (1991, "pc91_pca_tot_p"),
        (2001, "pc01_pca_tot_p"),
        (2011, "pc11_pca_tot_p"),
    ]:
        st = skew_stats(panel[col].to_numpy())
        trend_rows.append({"year": year, "panel": "balanced_rural_91_01_11", **st})
    pd.DataFrame(trend_rows).to_csv(out_dir / "decade_trend_1991_2011.csv", index=False)

    # 5. Public-goods deficit skew (Antyodaya 2020)
    pg_specs = [
        ("No All-Weather Road", "is_village_connected_to_all_weat"),
        ("No Piped Water (Full)", "piped_water_fully_covered"),
        ("No High School", "availability_of_high_school"),
        ("No Bank", "is_bank_available"),
        ("No ATM", "is_atm_available"),
        ("No Broadband", "is_broadband_available"),
    ]
    pg_rows = []
    ant_valid = df[df["total_population"].notna() & (df["total_population"] > 0)]
    for label, col in pg_specs:
        sub = ant_valid[ant_valid[col].notna()].copy()
        # Antyodaya availability flags are 0/1 (or 1=Yes, 0=No)
        lacks = sub[col] == 0
        pop_lacking = sub.loc[lacks, "total_population"].to_numpy()
        total_reported_pop = float(sub["total_population"].sum())
        st = skew_stats(pop_lacking)
        pg_rows.append(
            {
                "deficit": label,
                "villages_lacking": int(lacks.sum()),
                "villages_reporting": len(sub),
                "pop_lacking_m": st["total"] / 1e6,
                "pct_rural_pop_lacking": 100.0 * st["total"] / total_reported_pop,
                "top_5k_share": (
                    float(
                        np.sort(pop_lacking)[::-1][: min(5_000, len(pop_lacking))].sum()
                        / st["total"]
                    )
                    if st["total"] > 0
                    else float("nan")
                ),
                "top_10pct_lacking_share": st["top_10pct"],
                "villages_for_50pct_deficit": st["n_for_50"],
                "pct_lacking_vil_for_50pct": st["pct_for_50"],
                "gini": st["gini"],
            }
        )
    pd.DataFrame(pg_rows).to_csv(
        out_dir / "public_goods_deficit_skew_2020.csv", index=False
    )

    print(f"Wrote 5 result tables to {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shrug-dir", type=Path, default=DEFAULT_SHRUG_DIR)
    parser.add_argument(
        "--out-dir", type=Path, default=Path(__file__).resolve().parents[1] / "results"
    )
    args = parser.parse_args()
    run_analysis(args.shrug_dir, args.out_dir)


if __name__ == "__main__":
    main()
