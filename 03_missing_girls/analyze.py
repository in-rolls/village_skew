"""03: FDR-controlled excess missing girls (0-6) and multi-level targeting."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

from common.shrug import (
    ALL_STATES,
    DEFAULT_SHRUG_DIR,
    NATURAL_F_PER_M,
    bh_fdr_abnormal_csr,
    load_rural_shrid_states,
    read_dta_from_zip,
    skew_stats,
)

HERE = Path(__file__).resolve().parent


def _prep(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["f_ill_7plus"] = np.maximum(out["pc11_pca_f_ill"] - out["pc11_pca_f_06"], 0.0)
    out["missing_girls_06"] = np.maximum(
        0.0, NATURAL_F_PER_M * out["pc11_pca_m_06"] - out["pc11_pca_f_06"]
    )
    return out


def run(shrug_dir: Path) -> None:
    res_dir = HERE / "results"
    fig_dir = HERE / "figs"
    res_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    cols = [
        "pc11_pca_tot_p",
        "pc11_pca_f_06",
        "pc11_pca_m_06",
        "pc11_pca_f_ill",
        "pc11_pca_p_sc",
        "pc11_pca_p_st",
    ]
    rural_states = load_rural_shrid_states(shrug_dir)
    vil = _prep(
        rural_states.merge(
            read_dta_from_zip(
                shrug_dir,
                "shrug-pca11-dta.zip",
                "pc11_pca_clean_shrid.dta",
                ["shrid2", *cols],
            ),
            on="shrid2",
        )
    )
    subdist = _prep(
        read_dta_from_zip(
            shrug_dir,
            "shrug-pca11-dta.zip",
            "pc11_pca_clean_pc11subdist.dta",
            ["pc11_state_id", "pc11_subdistrict_id", *cols],
        )
    )
    dist = _prep(
        read_dta_from_zip(
            shrug_dir,
            "shrug-pca11-dta.zip",
            "pc11_pca_clean_pc11dist.dta",
            ["pc11_state_id", "pc11_district_id", *cols],
        )
    )

    mg_rows = []
    for level_name, frame in [
        ("District (all)", dist),
        ("Subdistrict / Block (all)", subdist),
        ("Village (rural, all)", vil),
    ]:
        m = frame["pc11_pca_m_06"].to_numpy(dtype=float)
        f = frame["pc11_pca_f_06"].to_numpy(dtype=float)
        valid = (m + f) > 0
        sig = bh_fdr_abnormal_csr(m[valid], f[valid], alpha=0.01)
        mg_raw = np.maximum(0.0, NATURAL_F_PER_M * m[valid] - f[valid])
        mg_sig = np.where(sig, mg_raw, 0.0)
        st = skew_stats(mg_sig)
        mg_rows.append(
            {
                "level": level_name,
                "n_units": int(valid.sum()),
                "sig_units_fdr1pct": int(sig.sum()),
                "pct_sig_units": 100.0 * float(sig.mean()),
                "raw_missing_girls_m": float(mg_raw.sum() / 1e6),
                "confirmed_missing_girls_m": float(mg_sig.sum() / 1e6),
                "units_for_50pct_confirmed": int(st["n_for_50"]),
                "pct_units_for_50pct_confirmed": st["pct_for_50"],
                "gini_confirmed": st["gini"],
            }
        )
    pd.DataFrame(mg_rows).to_csv(res_dir / "missing_girls_skew_2011.csv", index=False)

    sub_sig = bh_fdr_abnormal_csr(
        subdist["pc11_pca_m_06"].to_numpy(float),
        subdist["pc11_pca_f_06"].to_numpy(float),
        alpha=0.01,
    )
    sub_df = subdist.copy()
    sub_df["sig"] = sub_sig
    sub_df["mg_sig"] = np.where(sub_sig, sub_df["missing_girls_06"], 0.0)
    sub_df["state"] = (
        sub_df["pc11_state_id"].map(ALL_STATES).fillna(sub_df["pc11_state_id"])
    )
    sub_s = sub_df.sort_values("mg_sig", ascending=False).reset_index(drop=True)
    n50_b = int(
        np.searchsorted(
            np.cumsum(sub_s["mg_sig"].to_numpy()) / sub_s["mg_sig"].sum(), 0.50
        )
        + 1
    )
    top_b = sub_s.iloc[:n50_b]
    mg_state = (
        sub_df.groupby("state")
        .agg(
            blocks=("sig", "size"),
            sig_blocks=("sig", "sum"),
            confirmed_missing_k=("mg_sig", lambda x: float(x.sum() / 1e3)),
        )
        .reset_index()
    )
    mg_state = mg_state.merge(
        top_b.groupby("state").size().rename("in_top50pct_blocks"),
        on="state",
        how="left",
    )
    mg_state["in_top50pct_blocks"] = (
        mg_state["in_top50pct_blocks"].fillna(0).astype(int)
    )
    mg_state["pct_sig_blocks"] = 100.0 * mg_state["sig_blocks"] / mg_state["blocks"]
    mg_state["share_natl_confirmed"] = (
        100.0 * mg_state["confirmed_missing_k"] / mg_state["confirmed_missing_k"].sum()
    )
    mg_state.sort_values("confirmed_missing_k", ascending=False).to_csv(
        res_dir / "state_hotspots_missing_girls.csv", index=False
    )

    ml_rows = []
    for metric_label, col in [
        ("Total Population", "pc11_pca_tot_p"),
        ("7+ Female Illiterates", "f_ill_7plus"),
        ("Scheduled Castes", "pc11_pca_p_sc"),
        ("Scheduled Tribes", "pc11_pca_p_st"),
        ("Excess Missing Girls (0-6)", "missing_girls_06"),
    ]:
        for lvl, frame in [
            ("Village (rural)", vil),
            ("Subdistrict / Block", subdist),
            ("District", dist),
        ]:
            st = skew_stats(frame[col].to_numpy())
            ml_rows.append(
                {
                    "level": lvl,
                    "metric": metric_label,
                    "n_units": int(st["n_units"]),
                    "units_for_50pct": int(st["n_for_50"]),
                    "pct_units_for_50pct": st["pct_for_50"],
                    "gini": st["gini"],
                }
            )
    ml_df = pd.DataFrame(ml_rows)
    ml_df.to_csv(res_dir / "multilevel_skew_2011.csv", index=False)

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    piv = ml_df.pivot(index="metric", columns="level", values="pct_units_for_50pct")
    order = [
        "Scheduled Tribes",
        "Excess Missing Girls (0-6)",
        "Scheduled Castes",
        "Total Population",
        "7+ Female Illiterates",
    ]
    piv = piv.loc[order, ["Village (rural)", "Subdistrict / Block", "District"]]
    ax = piv.plot(
        kind="barh",
        figsize=(8.8, 5.0),
        color=["#264653", "#2a9d8f", "#e76f51"],
        width=0.72,
    )
    ax.set_xlabel("% of Geographic Units Needed to Reach 50% of National Total")
    ax.set_title("Targeting Leverage by Administrative Level (2011 Census)")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(title="Level", loc="lower right")
    fig = ax.get_figure()
    fig.tight_layout()
    fig.savefig(fig_dir / "multilevel_skew.png", dpi=160)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shrug-dir", type=Path, default=DEFAULT_SHRUG_DIR)
    args = parser.parse_args()
    run(args.shrug_dir)


if __name__ == "__main__":
    main()
