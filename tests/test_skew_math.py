"""Unit tests for skew concentration math."""

from __future__ import annotations

import numpy as np
import pytest

from scripts.analyze_skew import gini, skew_stats


def test_gini_uniform_is_zero() -> None:
    assert gini(np.ones(100)) == pytest.approx(0.0, abs=1e-12)


def test_gini_point_mass_approaches_one() -> None:
    x = np.zeros(1000)
    x[0] = 100.0
    assert gini(x) == pytest.approx(0.999, abs=1e-6)


def test_skew_stats_monotone_and_exact() -> None:
    x = np.array([50.0, 25.0, 15.0, 10.0])
    st = skew_stats(x)
    assert st["n_villages"] == 4
    assert st["total"] == 100.0
    assert st["n_for_50"] == 1
    assert st["pct_for_50"] == pytest.approx(25.0)
    assert st["top_1pct"] <= st["top_5pct"] <= st["top_10pct"] <= st["top_50k"] <= 1.0
