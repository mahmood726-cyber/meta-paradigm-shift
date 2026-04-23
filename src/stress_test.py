"""
Meta-Paradigm Shift: High-Heterogeneity Stress Test
Enhances the 5-pillar engine with reviewer-suggested metrics (KL Divergence, Outlier Resilience).
"""

import json
import numpy as np
import pandas as pd

try:
    from .project_support import (
        DATA_DIR,
        STRESS_RESULTS_PATH,
        calculate_log_or,
        extract_primary_analysis,
        list_csv_files,
    )
except ImportError:
    from project_support import (
        DATA_DIR,
        STRESS_RESULTS_PATH,
        calculate_log_or,
        extract_primary_analysis,
        list_csv_files,
    )

PRIOR_MEAN = 0.0
PRIOR_VARIANCE = 1.0


def gaussian_kl_divergence(sample_mean: float, sample_variance: float) -> float:
    sample_variance = max(float(sample_variance), 1e-6)
    return 0.5 * (
        sample_variance / PRIOR_VARIANCE
        + ((PRIOR_MEAN - sample_mean) ** 2) / PRIOR_VARIANCE
        - 1
        + np.log(PRIOR_VARIANCE / sample_variance)
    )

def enhanced_analysis(df, review_id):
    sub_df, first_analysis = extract_primary_analysis(df)
    if sub_df is None:
        return None

    sub_df["log_or"] = sub_df.apply(calculate_log_or, axis=1)
    effects = np.array(
        [
            value[0]
            for value in sub_df["log_or"].tolist()
            if isinstance(value, tuple) and not np.isnan(value[0])
        ],
        dtype=float,
    )
    
    if len(effects) < 5:
        return None

    parametric_mean = np.mean(effects)
    cluster_median = np.median(effects)
    outlier_resilience = max(0.0, 1.0 - abs(parametric_mean - cluster_median))
    variance = float(np.var(effects))
    kl_div = gaussian_kl_divergence(float(parametric_mean), variance)

    sorted_effects = sorted(effects)
    gaps = np.diff(sorted_effects)
    void_signal = np.max(gaps) / (np.std(effects) + 1e-6)

    return {
        "review": review_id,
        "analysis": first_analysis,
        "study_count": len(effects),
        "variance": round(variance, 3),
        "outlier_resilience": round(float(outlier_resilience), 3),
        "kl_divergence": round(float(kl_div), 3),
        "void_signal": round(float(void_signal), 3),
        "verdict": "Resolved" if void_signal > 1.5 else "Stable"
    }

def main(data_dir=DATA_DIR, output_path=STRESS_RESULTS_PATH, top_n: int = 5):
    csv_files = list_csv_files(data_dir)
    print(f"Scanning {len(csv_files)} files for high-heterogeneity candidates...")
    
    candidates = []
    skipped = []
    for f in csv_files:
        try:
            df = pd.read_csv(f)
        except (OSError, UnicodeDecodeError, ValueError, pd.errors.ParserError) as exc:
            skipped.append({"review": f.stem, "error": str(exc)})
            continue
        res = enhanced_analysis(df, f.stem)
        if res:
            candidates.append(res)
        else:
            skipped.append({"review": f.stem, "error": "insufficient_valid_rows"})
            
    top_results = sorted(candidates, key=lambda x: x['variance'], reverse=True)[:top_n]
    output_path.write_text(json.dumps(top_results, indent=2), encoding="utf-8")
    
    print("\nTop 5 High-Heterogeneity Stress Test Results:")
    for c in top_results:
        print(f"- {c['review']}: Variance={c['variance']}, Void={c['void_signal']}, Verdict={c['verdict']}")
    if skipped:
        print(f"Skipped {len(skipped)} datasets.")
    return top_results, skipped

if __name__ == "__main__":
    main()
