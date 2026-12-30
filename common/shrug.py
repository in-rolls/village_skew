"""Shared SHRUG 2.0 data loaders, concentration metrics, and FDR helpers."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

DEFAULT_SHRUG_DIR = Path(__file__).resolve().parents[2] / "data" / "shrug" / "2.0"

NATURAL_F_PER_M = 1000.0 / 1050.0
CONSERVATIVE_P_GIRL = 100.0 / 207.0

MAJOR_STATES: dict[str, str] = {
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

ALL_STATES: dict[str, str] = {
    **MAJOR_STATES,
    "04": "Chandigarh",
    "07": "Delhi",
    "11": "Sikkim",
    "12": "Arunachal Pradesh",
    "13": "Nagaland",
    "14": "Manipur",
    "15": "Mizoram",
    "16": "Tripura",
    "17": "Meghalaya",
    "25": "Daman & Diu",
    "26": "Dadra & Nagar Haveli",
    "30": "Goa",
    "31": "Lakshadweep",
    "34": "Puducherry",
    "35": "Andaman & Nicobar",
}


def read_dta_from_zip(
    shrug_dir: Path, zip_name: str, member: str, columns: list[str]
) -> pd.DataFrame:
    """Read selected columns of a Stata file directly from a SHRUG zip archive."""
    with zipfile.ZipFile(shrug_dir / zip_name) as zf:
        with zf.open(member) as fh:
            buf = io.BytesIO(fh.read())
    return pd.read_stata(buf, columns=columns)


def load_rural_shrid_states(shrug_dir: Path) -> pd.DataFrame:
    """Return deduplicated rural shrid2 -> pc11_state_id mapping."""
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
    return rkey.drop_duplicates("shrid2")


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
    """Summarize top-tail concentration and Gini for a non-negative vector."""
    v = np.asarray(values, dtype=float)
    v = v[~np.isnan(v) & (v >= 0)]
    s = np.sort(v)[::-1]
    n = len(s)
    total = float(s.sum())
    if n == 0 or total == 0.0:
        return {
            "n_units": 0,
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
        "n_units": n,
        "total": total,
        "top_1pct": float(s[: max(1, round(0.01 * n))].sum() / total),
        "top_5pct": float(s[: max(1, round(0.05 * n))].sum() / total),
        "top_10pct": float(s[: max(1, round(0.10 * n))].sum() / total),
        "top_50k": float(s[: min(50_000, n)].sum() / total),
        "n_for_50": n_for_50,
        "pct_for_50": 100.0 * n_for_50 / n,
        "gini": gini(s),
    }


def bh_fdr_abnormal_csr(
    m_06: np.ndarray, f_06: np.ndarray, alpha: float = 0.01
) -> np.ndarray:
    """One-sided binomial z-test against conservative 935/1000 null with BH FDR."""
    n = m_06 + f_06
    denom = np.sqrt(
        np.maximum(n * CONSERVATIVE_P_GIRL * (1.0 - CONSERVATIVE_P_GIRL), 1e-9)
    )
    z = np.where(n > 0, (f_06 - n * CONSERVATIVE_P_GIRL) / denom, 0.0)
    pvals = norm.cdf(z)
    order = np.argsort(pvals)
    passed = pvals[order] <= alpha * np.arange(1, len(pvals) + 1) / len(pvals)
    sig = np.zeros(len(pvals), dtype=bool)
    if passed.any():
        sig[order[: int(np.where(passed)[0][-1]) + 1]] = True
    return sig
