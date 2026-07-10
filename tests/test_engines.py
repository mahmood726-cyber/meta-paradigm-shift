"""Boundary/behaviour tests for the analysis engines and comparator."""

import json

import numpy as np
import pandas as pd
import pytest

from src import comparator
from src.main import run_omega_engine
from src.stress_test import enhanced_analysis, gaussian_kl_divergence


def _study_frame(pairs, name="Outcome"):
    """Build a single-analysis frame from (exp_cases, exp_n, ctrl_cases, ctrl_n)."""
    rows = []
    for a, n1, c, n2 in pairs:
        rows.append(
            {
                "Analysis.number": 1,
                "Analysis.name": name,
                "Experimental.cases": a,
                "Experimental.N": n1,
                "Control.cases": c,
                "Control.N": n2,
            }
        )
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# run_omega_engine
# --------------------------------------------------------------------------
def test_omega_returns_none_for_single_study():
    # k = 1 valid effect -> below the len<2 guard -> None (no ZeroDivision).
    df = _study_frame([(5, 20, 3, 20)])
    assert run_omega_engine(df, "solo") is None


def test_omega_returns_none_when_no_analysis():
    assert run_omega_engine(pd.DataFrame(), "empty") is None


def test_omega_two_studies_produces_finite_metrics():
    df = _study_frame([(5, 20, 3, 20), (8, 40, 10, 40), (2, 15, 6, 15)])
    res = run_omega_engine(df, "rev")
    assert res is not None
    assert res["study_count"] == 3
    for key in ("ricci_stability", "frontier_signal", "research_exergy", "integrity_multiplier"):
        assert np.isfinite(res[key])
    assert res["frontier_status"] in ("EXPLORATORY", "MAPPED")


# --------------------------------------------------------------------------
# gaussian_kl_divergence / enhanced_analysis
# --------------------------------------------------------------------------
def test_kl_divergence_zero_variance_is_finite():
    # Variance floor prevents log(0)/div-by-zero.
    val = gaussian_kl_divergence(0.0, 0.0)
    assert np.isfinite(val)


def test_enhanced_analysis_needs_at_least_five_effects():
    df = _study_frame([(5, 20, 3, 20), (8, 40, 10, 40)])  # only 2
    assert enhanced_analysis(df, "rev") is None


def test_enhanced_analysis_with_five_effects():
    df = _study_frame(
        [(5, 20, 3, 20), (8, 40, 10, 40), (2, 15, 6, 15), (9, 30, 4, 30), (1, 12, 7, 12)]
    )
    res = enhanced_analysis(df, "rev")
    assert res is not None
    assert res["study_count"] == 5
    assert np.isfinite(res["variance"])
    assert res["verdict"] in ("Resolved", "Stable")


# --------------------------------------------------------------------------
# comparator fail-closed
# --------------------------------------------------------------------------
def test_comparator_fails_closed_without_baseline(tmp_path):
    omega = tmp_path / "omega.json"
    stress = tmp_path / "stress.json"
    omega.write_text(
        json.dumps(
            [
                {"ricci_stability": 0.7, "research_exergy": 12.0, "integrity_multiplier": 2.0},
                {"ricci_stability": 0.8, "research_exergy": 14.0, "integrity_multiplier": 2.5},
            ]
        )
    )
    stress.write_text(json.dumps([{"verdict": "Resolved"}, {"verdict": "Stable"}]))

    report = comparator.build_report(
        stress_results_path=stress,
        omega_results_path=omega,
        baseline_path=tmp_path / "missing_baseline.json",
    )
    assert report["modern_baseline"] is None
    assert report["comparison"]["baseline_present"] is False
    assert "fail" in report["comparison"]["verdict"].lower()


def test_comparator_raises_on_empty_results(tmp_path):
    omega = tmp_path / "omega.json"
    stress = tmp_path / "stress.json"
    omega.write_text(json.dumps([]))
    stress.write_text(json.dumps([]))
    with pytest.raises(ValueError):
        comparator.build_report(
            stress_results_path=stress,
            omega_results_path=omega,
            baseline_path=tmp_path / "nope.json",
        )
