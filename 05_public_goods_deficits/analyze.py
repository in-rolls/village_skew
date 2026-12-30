"""05: Public-goods deficit concentration in rural India (Antyodaya 2020)."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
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
    fig_dir = HERE / "figs"
    res_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    rural_states = load_rural_shrid_states(shrug_dir)
    ant_cols = [
        "shrid2",
        "total_population",
        "is_village_connected_to_all_weat",
        "piped_water_fully_covered",
        "availability_of_high_school",
        "is_bank_available",
        "is_atm_available",
        "is_broadband_available",
    ]
    ant = read_dta_from_zip(
        shrug_dir, "shrug-antyodaya-dta.zip", "antyodaya_shrid.dta", ant_cols
    )
    df = rural_states.merge(ant, on="shrid2", how="inner")
    df = df[df["total_population"].notna() & (df["total_population"] > 0)].copy()
    df["state"] = df["pc11_state_id"].map(ALL_STATES).fillna(df["pc11_state_id"])

    pg_specs = [
        ("No All-Weather Road", "is_village_connected_to_all_weat"),
        ("No Piped Water (Full)", "piped_water_fully_covered"),
        ("No High School", "availability_of_high_school"),
        ("No Bank", "is_bank_available"),
        ("No ATM", "is_atm_available"),
        ("No Broadband", "is_broadband_available"),
    ]
    pg_rows = []
    for label, col in pg_specs:
        sub = df[df[col].notna()]
        lacks = sub[col] == 0
        pop_lacking = sub.loc[lacks, "total_population"].to_numpy()
        tot_rep = float(sub["total_population"].sum())
        st = skew_stats(pop_lacking)
        pg_rows.append(
            {
                "deficit": label,
                "villages_lacking": int(lacks.sum()),
                "villages_reporting": len(sub),
                "pop_lacking_m": st["total"] / 1e6,
                "pct_rural_pop_lacking": 100.0 * st["total"] / tot_rep,
                "top_5k_share": float(
                    np.sort(pop_lacking)[::-1][: min(5_000, len(pop_lacking))].sum()
                    / st["total"]
                ),
                "top_10pct_lacking_share": st["top_10pct"],
                "villages_for_50pct_deficit": int(st["n_for_50"]),
                "pct_lacking_vil_for_50pct": st["pct_for_50"],
                "gini": st["gini"],
            }
        )
    pg_df = pd.DataFrame(pg_rows)
    pg_df.to_csv(res_dir / "public_goods_deficit_skew_2020.csv", index=False)

    rd = df[df["is_village_connected_to_all_weat"] == 0].sort_values(
        "total_population", ascending=False
    )
    n50_rd = int(skew_stats(rd["total_population"].to_numpy())["n_for_50"])
    top_rd = rd.iloc[:n50_rd]
    gr = (
        rd.groupby("state")
        .agg(
            unconnected_villages=("total_population", "size"),
            pop_lacking_m=("total_population", lambda x: float(x.sum() / 1e6)),
        )
        .reset_index()
    )
    gr = gr.merge(
        top_rd.groupby("state").size().rename("in_top50pct_villages"),
        on="state",
        how="left",
    )
    gr["in_top50pct_villages"] = gr["in_top50pct_villages"].fillna(0).astype(int)
    gr["share_natl_deficit"] = 100.0 * gr["pop_lacking_m"] / gr["pop_lacking_m"].sum()
    gr.sort_values("pop_lacking_m", ascending=False).to_csv(
        res_dir / "state_hotspots_road_deficit.csv", index=False
    )

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plot_pg = pg_df.sort_values("villages_for_50pct_deficit", ascending=True)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.barh(
        plot_pg["deficit"],
        plot_pg["villages_for_50pct_deficit"] / 1000.0,
        color="#2a9d8f",
    )
    for idx, row in enumerate(plot_pg.itertuples()):
        lbl = (
            f"{row.villages_for_50pct_deficit:,} vil "
            f"({row.pop_lacking_m:.0f}M lacking)"
        )
        ax.text(
            row.villages_for_50pct_deficit / 1000.0 + 1.0,
            idx,
            lbl,
            va="center",
            fontsize=8.5,
        )
    ax.set_xlabel(
        "Thousands of Underserved Villages Needed to Reach 50% of Deficit Population"
    )
    ax.set_title(
        "Concentration of Public-Goods Deficits in Rural India (Antyodaya 2020)"
    )
    ax.set_xlim(0, plot_pg["villages_for_50pct_deficit"].max() / 1000.0 * 1.45)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    fig.tight_layout()
    fig.savefig(fig_dir / "public_goods_deficit_skew.png", dpi=160)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shrug-dir", type=Path, default=DEFAULT_SHRUG_DIR)
    args = parser.parse_args()
    run(args.shrug_dir)


if __name__ == "__main__":
    main()
