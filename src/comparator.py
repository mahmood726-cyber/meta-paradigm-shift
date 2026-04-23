"""
Meta-Paradigm Shift: Comparative Mathematical Evaluation
Builds a bounded comparison report from validated inputs only.
"""

import json
from pathlib import Path

try:
    from .project_support import COMPARISON_REPORT_PATH, OMEGA_RESULTS_PATH, STRESS_RESULTS_PATH
except ImportError:
    from project_support import COMPARISON_REPORT_PATH, OMEGA_RESULTS_PATH, STRESS_RESULTS_PATH

BASELINE_PATH = COMPARISON_REPORT_PATH.with_name("modern_method_baseline.json")
REQUIRED_BASELINE_FIELDS = {"pooled_effect", "ci_95", "i_squared", "p_val", "method"}


def load_json(path: Path):
    path = Path(path)
    return json.loads(path.read_text(encoding="utf-8"))


def summarize_novel_framework(omega_results, stress_results):
    resolved_voids = sum(1 for result in stress_results if str(result.get("verdict", "")).lower() == "resolved")
    return {
        "mean_ricci_stability": round(
            sum(result["ricci_stability"] for result in omega_results) / max(len(omega_results), 1),
            3,
        ),
        "mean_research_exergy": round(
            sum(result["research_exergy"] for result in omega_results) / max(len(omega_results), 1),
            3,
        ),
        "mean_integrity_multiplier": round(
            sum(result["integrity_multiplier"] for result in omega_results) / max(len(omega_results), 1),
            3,
        ),
        "stress_cases_reviewed": len(stress_results),
        "resolved_voids": resolved_voids,
        "method": "Omega / Stress Audit Summary",
    }


def validate_baseline(baseline):
    missing_fields = sorted(REQUIRED_BASELINE_FIELDS - set(baseline))
    if missing_fields:
        raise ValueError(f"Validated baseline missing fields: {', '.join(missing_fields)}")


def compare_to_baseline(modern_baseline, novel_summary):
    return {
        "baseline_present": True,
        "void_resolution_rate": round(
            novel_summary["resolved_voids"] / max(novel_summary["stress_cases_reviewed"], 1),
            3,
        ),
        "integrity_advantage": round(novel_summary["mean_integrity_multiplier"] - 1.0, 3),
        "baseline_i_squared": modern_baseline["i_squared"],
        "verdict": "Comparison limited to supplied validated baseline inputs.",
    }


def build_report(
    stress_results_path=STRESS_RESULTS_PATH,
    omega_results_path=OMEGA_RESULTS_PATH,
    baseline_path=BASELINE_PATH,
):
    stress_results = load_json(Path(stress_results_path))
    omega_results = load_json(Path(omega_results_path))
    if not stress_results:
        raise ValueError(f"No stress results found in {stress_results_path}")
    if not omega_results:
        raise ValueError(f"No Omega results found in {omega_results_path}")

    novel_summary = summarize_novel_framework(omega_results, stress_results)
    report = {
        "modern_baseline": None,
        "novel_framework": novel_summary,
        "comparison": {
            "baseline_present": False,
            "verdict": "No validated modern baseline supplied. Comparator failed closed instead of generating a mock superiority claim.",
        },
    }

    baseline_path = Path(baseline_path)
    if baseline_path.exists():
        baseline = load_json(baseline_path)
        validate_baseline(baseline)
        report["modern_baseline"] = baseline
        report["comparison"] = compare_to_baseline(baseline, novel_summary)
    return report


def main(
    stress_results_path=STRESS_RESULTS_PATH,
    omega_results_path=OMEGA_RESULTS_PATH,
    output_path=COMPARISON_REPORT_PATH,
    baseline_path=BASELINE_PATH,
):
    report = build_report(
        stress_results_path=stress_results_path,
        omega_results_path=omega_results_path,
        baseline_path=baseline_path,
    )
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    main()
