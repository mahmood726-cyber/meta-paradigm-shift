"""Import smoke test.

Guards against the regression where ``src/project_support.py`` was missing and
every entry point crashed on import (finding F1). If any of the six modules
fails to import, this test fails.
"""

import importlib

import pytest

MODULES = [
    "src.project_support",
    "src.main",
    "src.stress_test",
    "src.comparator",
    "src.truth_cert",
    "src.update_dashboard",
    "src.check_dashboard",
]


@pytest.mark.parametrize("module_name", MODULES)
def test_module_imports(module_name):
    module = importlib.import_module(module_name)
    assert module is not None


def test_project_support_exports_required_symbols():
    import src.project_support as ps

    for symbol in (
        "PROJECT_ROOT",
        "DATA_DIR",
        "OMEGA_RESULTS_PATH",
        "STRESS_RESULTS_PATH",
        "COMPARISON_REPORT_PATH",
        "TRUTH_CERT_PATH",
        "DASHBOARD_PATH",
        "list_csv_files",
        "extract_primary_analysis",
        "calculate_log_or",
        "hash_file",
        "hash_directory_manifest",
        "default_ihme_datasets_dir",
    ):
        assert hasattr(ps, symbol), f"project_support missing {symbol}"
