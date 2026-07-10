"""Unit tests for the effect-size and support primitives in project_support."""

import math

import numpy as np
import pandas as pd
import pytest

from src import project_support as ps


# --------------------------------------------------------------------------
# calculate_log_or
# --------------------------------------------------------------------------
def test_log_or_hand_computed_no_correction():
    # 2x2: exp 7/22, control 9/26 -> no zero cell, no continuity correction.
    row = pd.Series(
        {
            "Experimental.cases": 7,
            "Experimental.N": 22,
            "Control.cases": 9,
            "Control.N": 26,
        }
    )
    log_or, se, total_n = ps.calculate_log_or(row)
    assert log_or == pytest.approx(-0.1261512853269, abs=1e-9)
    assert se == pytest.approx(0.6160019886710475, abs=1e-9)
    # No correction => total is the raw arm sizes.
    assert total_n == 48.0


def test_log_or_zero_cell_applies_haldane_correction():
    # exp 0/10 has a zero event cell -> 0.5 added to every cell.
    row = pd.Series(
        {
            "Experimental.cases": 0,
            "Experimental.N": 10,
            "Control.cases": 5,
            "Control.N": 10,
        }
    )
    log_or, se, total_n = ps.calculate_log_or(row)
    assert log_or == pytest.approx(-3.044522437723423, abs=1e-9)
    assert se == pytest.approx(1.5680798636786517, abs=1e-9)
    # Corrected total = n1 + n2 + 2 (0.5 added to each of the four cells).
    assert total_n == 22.0


def test_log_or_no_correction_when_no_zero_cell():
    # Sanity: a symmetric non-zero table gives log OR exactly 0 and no +2.
    row = pd.Series(
        {
            "Experimental.cases": 5,
            "Experimental.N": 10,
            "Control.cases": 5,
            "Control.N": 10,
        }
    )
    log_or, se, total_n = ps.calculate_log_or(row)
    assert log_or == pytest.approx(0.0, abs=1e-12)
    assert total_n == 20.0


@pytest.mark.parametrize(
    "row",
    [
        {"Experimental.cases": np.nan, "Experimental.N": 10, "Control.cases": 5, "Control.N": 10},
        {"Experimental.cases": 5, "Experimental.N": np.nan, "Control.cases": 5, "Control.N": 10},
        {"Experimental.cases": 5, "Experimental.N": 0, "Control.cases": 5, "Control.N": 10},
        {"Experimental.cases": 12, "Experimental.N": 10, "Control.cases": 5, "Control.N": 10},  # events > N
    ],
)
def test_log_or_invalid_rows_return_nan_tuple(row):
    result = ps.calculate_log_or(pd.Series(row))
    assert all(isinstance(v, float) and math.isnan(v) for v in result)


# --------------------------------------------------------------------------
# extract_primary_analysis
# --------------------------------------------------------------------------
def _frame(names, numbers=None):
    n = len(names)
    numbers = numbers or [1] * n
    return pd.DataFrame(
        {
            "Analysis.number": numbers,
            "Analysis.name": names,
            "Experimental.cases": [1] * n,
            "Experimental.N": [10] * n,
            "Control.cases": [2] * n,
            "Control.N": [10] * n,
        }
    )


def test_extract_primary_groups_by_name_not_number():
    # Two different analyses that reuse Analysis.number == 1 (a within-group
    # counter). Grouping by name must pick only the first analysis's 2 rows.
    df = _frame(["Mortality", "Mortality", "Relapse", "Relapse"], numbers=[1, 1, 1, 1])
    sub, name = ps.extract_primary_analysis(df)
    assert name == "Mortality"
    assert len(sub) == 2


def test_extract_primary_strips_name_whitespace():
    df = _frame(["  Outcome\xa0", "  Outcome\xa0"])
    _, name = ps.extract_primary_analysis(df)
    assert name == "Outcome"


def test_extract_primary_none_on_empty():
    assert ps.extract_primary_analysis(pd.DataFrame()) == (None, None)


def test_extract_primary_none_when_columns_missing():
    df = pd.DataFrame({"Analysis.name": ["x"], "foo": [1]})
    assert ps.extract_primary_analysis(df) == (None, None)


# --------------------------------------------------------------------------
# list_csv_files / hashing / ihme dir
# --------------------------------------------------------------------------
def test_list_csv_files_sorted(tmp_path):
    (tmp_path / "b.csv").write_text("x")
    (tmp_path / "a.csv").write_text("x")
    (tmp_path / "note.txt").write_text("x")
    files = ps.list_csv_files(tmp_path)
    assert [f.name for f in files] == ["a.csv", "b.csv"]


def test_list_csv_files_missing_dir_returns_empty(tmp_path):
    assert ps.list_csv_files(tmp_path / "nope") == []


def test_hash_file_missing_returns_none(tmp_path):
    assert ps.hash_file(tmp_path / "absent.bin") is None


def test_hash_file_stable(tmp_path):
    p = tmp_path / "f.bin"
    p.write_bytes(b"hello")
    import hashlib

    assert ps.hash_file(p) == hashlib.sha256(b"hello").hexdigest()


def test_hash_directory_manifest(tmp_path):
    assert ps.hash_directory_manifest(tmp_path) == (None, 0)  # empty
    (tmp_path / "a.csv").write_text("1")
    (tmp_path / "b.csv").write_text("2")
    manifest_hash, count = ps.hash_directory_manifest(tmp_path)
    assert count == 2
    assert isinstance(manifest_hash, str) and len(manifest_hash) == 64


def test_default_ihme_dir_env_override_and_no_hardcoded_path(monkeypatch, tmp_path):
    monkeypatch.setenv("IHME_DATASETS_DIR", str(tmp_path))
    assert ps.default_ihme_datasets_dir() == tmp_path
    monkeypatch.delenv("IHME_DATASETS_DIR", raising=False)
    fallback = ps.default_ihme_datasets_dir()
    # Fallback is repo-relative, never a user-specific absolute path.
    assert "Users" not in str(fallback)
    assert fallback == ps.PROJECT_ROOT / "ihme-data"
