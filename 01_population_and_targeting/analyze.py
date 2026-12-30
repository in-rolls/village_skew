"""01: National rural population skew, targeting overlap, state skew & 1991-2011."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
import pandas as pd

from common.shrug import (
    DEFAULT_SHRUG_DIR,
    MAJOR_STATES,
    load_rural_shrid_states,
    read_dta_from_zip,
    skew_stats,
)

HERE = Path(__file__).resolve().parent


def run(shrug_dir: Path) -> None:
    res_dir = HERE / "results"
    fig_dir = HERE / "figs"
    res_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    rural_states = load_rural_shrid_states(shrug_dir)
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

    ant = read_dta_from_zip(
        shrug_dir,
        "shrug-antyodaya-dta.zip",
        "antyodaya_shrid.dta",
        [
            "shrid2",
            "total_population",
            "total_hhd_engaged_in_farm_activi",
            "total_hhd_engaged_in_non_farm_ac",
        ],
    )
    df = df.merge(ant, on="shrid2", how="left")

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
    nat_rows = [
        {"outcome": label, "column": col, **skew_stats(df[col].to_numpy())}
        for label, col in outcome_specs
    ]
    pd.DataFrame(nat_rows).to_csv(res_dir / "national_outcomes_skew.csv", index=False)

    top50k_mask = df.index.isin(df["pc11_pca_tot_p"].nlargest(50_000).index)
    ov_rows = []
    for label, col in outcome_specs:
        valid = df[col].notna() & (df[col] >= 0)
        tot = float(df.loc[valid, col].sum())
        in_pop = float(df.loc[valid & top50k_mask, col].sum() / tot)
        in_own = skew_stats(df[col].to_numpy())["top_50k"]
        ov_rows.append(
            {
                "group": label,
                "in_top50k_pop": in_pop,
                "in_own_top50k": in_own,
                "miss_pp": 100.0 * (in_own - in_pop),
            }
        )
    ov_df = pd.DataFrame(ov_rows)
    ov_df.to_csv(res_dir / "targeting_overlap.csv", index=False)

    state_rows = []
    for sid, sname in MAJOR_STATES.items():
        sub = df.loc[df["pc11_state_id"] == sid, "pc11_pca_tot_p"].to_numpy()
        if len(sub) > 0:
            state_rows.append({"state_id": sid, "state": sname, **skew_stats(sub)})
    st_df = pd.DataFrame(state_rows).sort_values("total", ascending=False)
    st_df.to_csv(res_dir / "state_skew_2011.csv", index=False)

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
        .merge(pca91, on="shrid2")
        .merge(pca01, on="shrid2")
        .merge(pca11[["shrid2", "pc11_pca_tot_p"]], on="shrid2")
    )
    panel = panel[
        (panel["pc91_pca_tot_p"] > 0)
        & (panel["pc01_pca_tot_p"] > 0)
        & (panel["pc11_pca_tot_p"] > 0)
    ]
    trend_rows = [
        {"year": yr, **skew_stats(panel[col].to_numpy())}
        for yr, col in [
            (1991, "pc91_pca_tot_p"),
            (2001, "pc01_pca_tot_p"),
            (2011, "pc11_pca_tot_p"),
        ]
    ]
    pd.DataFrame(trend_rows).to_csv(res_dir / "decade_trend_1991_2011.csv", index=False)

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plot_ov = ov_df[ov_df["group"] != "Rural Pop (2020 Antyodaya)"].sort_values(
        "miss_pp", ascending=True
    )
    fig, ax = plt.subplots(figsize=(8.5, 5.0))
    y = range(len(plot_ov))
    ax.hlines(
        y=y,
        xmin=plot_ov["in_top50k_pop"] * 100,
        xmax=plot_ov["in_own_top50k"] * 100,
        color="#999999",
        linewidth=2,
        zorder=1,
    )
    ax.scatter(
        plot_ov["in_top50k_pop"] * 100,
        y,
        color="#1f77b4",
        s=65,
        label="In Top 50k Villages by Total Pop",
        zorder=2,
    )
    ax.scatter(
        plot_ov["in_own_top50k"] * 100,
        y,
        color="#d62728",
        s=65,
        label="In Group's Own Top 50k Villages",
        zorder=2,
    )
    ax.set_yticks(list(y))
    ax.set_yticklabels(plot_ov["group"])
    ax.set_xlabel("Share of National Rural Group Captured (%)")
    ax.set_title("The 50k-Village Targeting Gap: Total Pop vs. Group-Specific Top 50k")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()
    fig.savefig(fig_dir / "targeting_gap.png", dpi=160)
    plt.close(fig)

    plot_st = st_df.sort_values("pct_for_50", ascending=True)
    fig, ax = plt.subplots(figsize=(8.5, 6.0))
    colors = [
        "#d62728" if s in {"Uttarakhand", "Karnataka", "Bihar"} else "#4c78a8"
        for s in plot_st["state"]
    ]
    ax.barh(plot_st["state"], plot_st["pct_for_50"], color=colors)
    ax.axvline(
        13.2, color="#333333", linestyle="--", linewidth=1.2, label="All-India (13.2%)"
    )
    ax.set_xlabel("% of Villages Needed to Reach 50% of State Rural Population")
    ax.set_title("Within-State Rural Village Concentration (2011 Census)")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(fig_dir / "state_skew_bar.png", dpi=160)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shrug-dir", type=Path, default=DEFAULT_SHRUG_DIR)
    args = parser.parse_args()
    run(args.shrug_dir)


if __name__ == "__main__":
    main()
