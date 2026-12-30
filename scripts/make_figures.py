"""Generate publication-quality figures from ``results/*.csv``."""

from __future__ import annotations

from pathlib import Path

import matplotlib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
FIGS = ROOT / "figs"


def main() -> None:
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    FIGS.mkdir(parents=True, exist_ok=True)

    # 1. Targeting overlap dumbbell chart (Top 50k Pop vs. Own Top 50k)
    ov = pd.read_csv(RESULTS / "targeting_overlap.csv")
    ov = ov[ov["group"] != "Rural Pop (2020 Antyodaya)"].sort_values(
        "miss_pp", ascending=True
    )
    fig, ax = plt.subplots(figsize=(8.5, 5.0))
    y = range(len(ov))
    ax.hlines(
        y=y,
        xmin=ov["in_top50k_pop"] * 100,
        xmax=ov["in_own_top50k"] * 100,
        color="#999999",
        linewidth=2,
        zorder=1,
    )
    ax.scatter(
        ov["in_top50k_pop"] * 100,
        y,
        color="#1f77b4",
        s=65,
        label="In Top 50k Villages by Total Pop",
        zorder=2,
    )
    ax.scatter(
        ov["in_own_top50k"] * 100,
        y,
        color="#d62728",
        s=65,
        label="In Group's Own Top 50k Villages",
        zorder=2,
    )
    ax.set_yticks(list(y))
    ax.set_yticklabels(ov["group"])
    ax.set_xlabel("Share of National Rural Group Captured (%)")
    ax.set_title("The 50k-Village Targeting Gap: Total Pop vs. Group-Specific Top 50k")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()
    fig.savefig(FIGS / "targeting_gap.png", dpi=160)
    plt.close(fig)

    # 2. State-by-state % of villages needed to reach 50% of rural population
    st = pd.read_csv(RESULTS / "state_skew_2011.csv").sort_values(
        "pct_for_50", ascending=True
    )
    fig, ax = plt.subplots(figsize=(8.5, 6.0))
    colors = [
        "#d62728" if s in {"Uttarakhand", "Karnataka", "Bihar"} else "#4c78a8"
        for s in st["state"]
    ]
    ax.barh(st["state"], st["pct_for_50"], color=colors)
    ax.axvline(
        13.2, color="#333333", linestyle="--", linewidth=1.2, label="All-India (13.2%)"
    )
    ax.set_xlabel("% of Villages Needed to Reach 50% of State Rural Population")
    ax.set_title("Within-State Rural Village Concentration (2011 Census)")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(FIGS / "state_skew_bar.png", dpi=160)
    plt.close(fig)

    # 3. Public-goods deficit concentration (Antyodaya 2020)
    pg = pd.read_csv(RESULTS / "public_goods_deficit_skew_2020.csv").sort_values(
        "villages_for_50pct_deficit", ascending=True
    )
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.barh(pg["deficit"], pg["villages_for_50pct_deficit"] / 1000.0, color="#2a9d8f")
    for idx, row in enumerate(pg.itertuples()):
        label = (
            f"{row.villages_for_50pct_deficit:,} vil "
            f"({row.pop_lacking_m:.0f}M lacking)"
        )
        ax.text(
            row.villages_for_50pct_deficit / 1000.0 + 1.0,
            idx,
            label,
            va="center",
            fontsize=8.5,
        )
    ax.set_xlabel(
        "Thousands of Underserved Villages Needed to Reach 50% of Deficit Population"
    )
    ax.set_title(
        "Concentration of Public-Goods Deficits in Rural India (Antyodaya 2020)"
    )
    ax.set_xlim(0, pg["villages_for_50pct_deficit"].max() / 1000.0 * 1.45)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    fig.tight_layout()
    fig.savefig(FIGS / "public_goods_deficit_skew.png", dpi=160)
    plt.close(fig)

    # 4. Multi-level concentration: Village vs. Block vs. District (% units -> 50%)
    ml = pd.read_csv(RESULTS / "multilevel_skew_2011.csv")
    piv = ml.pivot(index="metric", columns="level", values="pct_units_for_50pct")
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
    fig.savefig(FIGS / "multilevel_skew.png", dpi=160)
    plt.close(fig)

    print(f"Wrote 4 figures to {FIGS}")


if __name__ == "__main__":
    main()
