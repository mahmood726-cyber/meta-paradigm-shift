"""
Shared support module for the Meta-Paradigm Shift pipeline.

Defines repo-relative paths, dataset discovery, and the effect-size
primitives (log odds ratio + primary-analysis extraction) that every
entry point imports. Kept dependency-light (numpy + pandas only) and
free of hardcoded absolute paths so a fresh clone is runnable.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

import numpy as np

# --------------------------------------------------------------------------
# Repo-relative paths
# --------------------------------------------------------------------------
# This file lives at <PROJECT_ROOT>/src/project_support.py
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

OMEGA_RESULTS_PATH = PROJECT_ROOT / "v5_omega_results.json"
STRESS_RESULTS_PATH = PROJECT_ROOT / "stress_test_results.json"
COMPARISON_REPORT_PATH = PROJECT_ROOT / "mathematical_superiority_report.json"
TRUTH_CERT_PATH = PROJECT_ROOT / "truth_cert_bundle.json"
DASHBOARD_PATH = PROJECT_ROOT / "dashboard" / "index.html"

# Columns required to compute a 2x2 log odds ratio.
_OR_COLUMNS = (
    "Experimental.cases",
    "Experimental.N",
    "Control.cases",
    "Control.N",
)


def default_ihme_datasets_dir() -> Path:
    """Return the IHME datasets directory.

    Resolved from the ``IHME_DATASETS_DIR`` environment variable when set,
    otherwise a repo-local ``ihme-data`` fallback. Never returns a hardcoded
    user-specific absolute path; the anchor is simply reported as missing when
    the directory does not exist.
    """
    env = os.environ.get("IHME_DATASETS_DIR")
    if env:
        return Path(env)
    return PROJECT_ROOT / "ihme-data"


def list_csv_files(data_dir=DATA_DIR):
    """Return a sorted list of ``*.csv`` files under ``data_dir``.

    Returns an empty list when the directory does not exist.
    """
    data_dir = Path(data_dir)
    if not data_dir.exists():
        return []
    return sorted(data_dir.glob("*.csv"))


def extract_primary_analysis(df):
    """Extract the rows belonging to the dataset's primary (first) analysis.

    The primary analysis is identified by the ``Analysis.name`` of the first
    row; all rows sharing that name (including subgroup rows) are returned,
    matching the exported Pairwise70 layout. ``Analysis.number`` is only a
    within-group counter and is reused across comparisons, so it is not a safe
    grouping key.

    Returns ``(sub_df, analysis_name)`` or ``(None, None)`` when the frame is
    empty or lacks the columns needed to identify an analysis.
    """
    if df is None or len(df) == 0:
        return None, None

    required = _OR_COLUMNS
    if not all(col in df.columns for col in required):
        return None, None

    if "Analysis.name" in df.columns:
        first_name = df["Analysis.name"].iloc[0]
        sub_df = df[df["Analysis.name"] == first_name]
        # Report a cleaned name (trailing/leading whitespace incl. non-breaking
        # spaces stripped); the raw value is still used for row selection.
        analysis_name = None if _is_missing(first_name) else str(first_name).strip()
    elif "Analysis.number" in df.columns:
        first_number = df["Analysis.number"].iloc[0]
        sub_df = df[df["Analysis.number"] == first_number]
        analysis_name = None
    else:
        return None, None

    if len(sub_df) == 0:
        return None, None

    return sub_df, analysis_name


def _is_missing(value) -> bool:
    try:
        return value is None or (isinstance(value, float) and np.isnan(value))
    except TypeError:
        return value is None


def _to_float(value):
    try:
        out = float(value)
    except (TypeError, ValueError):
        return np.nan
    return out


def calculate_log_or(row):
    """Compute the log odds ratio for a single 2x2 study row.

    Reads ``Experimental.cases`` / ``Experimental.N`` (treatment events / n)
    and ``Control.cases`` / ``Control.N`` (control events / n). A 0.5
    continuity correction is applied to every cell only when at least one of
    the four cells (events or non-events in either arm) is zero -- the
    standard conditional (Haldane-Anscombe) correction.

    Returns ``(log_or, se, total_n)`` as floats, or a tuple of ``np.nan`` when
    the row is invalid (missing values, non-positive arm sizes, or events
    exceeding the arm total).
    """
    invalid = (np.nan, np.nan, np.nan)

    a = _to_float(row.get("Experimental.cases") if hasattr(row, "get") else row["Experimental.cases"])
    n1 = _to_float(row.get("Experimental.N") if hasattr(row, "get") else row["Experimental.N"])
    c = _to_float(row.get("Control.cases") if hasattr(row, "get") else row["Control.cases"])
    n2 = _to_float(row.get("Control.N") if hasattr(row, "get") else row["Control.N"])

    if any(np.isnan(v) for v in (a, n1, n2, c)):
        return invalid
    # Arm totals must be positive and events must fit inside the arm.
    if n1 <= 0 or n2 <= 0:
        return invalid
    if a < 0 or c < 0 or a > n1 or c > n2:
        return invalid

    a_ne = n1 - a  # experimental non-events
    c_ne = n2 - c  # control non-events

    cells = (a, a_ne, c, c_ne)
    if any(cell == 0 for cell in cells):
        a += 0.5
        a_ne += 0.5
        c += 0.5
        c_ne += 0.5

    # Total analysed patients = sum of the (possibly corrected) four cells;
    # for corrected rows this is n1 + n2 + 2, matching the pipeline's exports.
    total_n = a + a_ne + c + c_ne

    odds_exp = a / a_ne
    odds_ctrl = c / c_ne
    log_or = float(np.log(odds_exp) - np.log(odds_ctrl))
    se = float(np.sqrt(1.0 / a + 1.0 / a_ne + 1.0 / c + 1.0 / c_ne))

    return log_or, se, float(total_n)


def hash_file(path):
    """Return the hex SHA-256 of a file, or ``None`` when it does not exist."""
    path = Path(path)
    if not path.exists() or not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hash_directory_manifest(data_dir, pattern: str = "*.csv"):
    """Hash a directory's file manifest deterministically.

    Returns ``(manifest_hash, file_count)``. The manifest hash is the SHA-256
    over each file's ``name:filehash`` line (sorted by name), so it is stable
    across platforms and file orderings. Returns ``(None, 0)`` when the
    directory is missing or contains no matching files.
    """
    data_dir = Path(data_dir)
    if not data_dir.exists() or not data_dir.is_dir():
        return None, 0

    files = sorted(data_dir.glob(pattern), key=lambda p: p.name)
    if not files:
        return None, 0

    digest = hashlib.sha256()
    for f in files:
        file_hash = hash_file(f)
        if file_hash is None:
            continue
        digest.update(f"{f.name}:{file_hash}\n".encode("utf-8"))
    return digest.hexdigest(), len(files)
