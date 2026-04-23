"""
Meta-Paradigm Shift: The Frontier Oracle (v5.0 - Omega)
Final integration of Frontier Mapping, Exergy Auditing,
and Ricci-Flow manifold stability analysis.
"""

import json

import numpy as np
import pandas as pd

try:
    from .project_support import (
        DATA_DIR,
        OMEGA_RESULTS_PATH,
        calculate_log_or,
        extract_primary_analysis,
        list_csv_files,
    )
except ImportError:
    from project_support import (
        DATA_DIR,
        OMEGA_RESULTS_PATH,
        calculate_log_or,
        extract_primary_analysis,
        list_csv_files,
    )

def run_omega_engine(df, review_id, burden_intensity: float = 0.82, entropy_reduction: float = 0.58):
    sub_df, first_analysis = extract_primary_analysis(df)
    if sub_df is None:
        return None

    effects_data = sub_df.apply(calculate_log_or, axis=1)
    log_ors = np.array([x[0] for x in effects_data if not np.isnan(x[0])], dtype=float)
    sample_sizes = np.array([x[2] for x in effects_data if not np.isnan(x[2])], dtype=float)

    if len(log_ors) < 2:
        return None

    # 1. Manifold Geometry (Ricci-Flow Stability Proxy)
    std_dev = np.std(log_ors) + 1e-6
    manifold_curvature = np.max(np.abs(np.diff(sorted(log_ors)))) / std_dev
    ricci_stability = 1.0 / (1.0 + manifold_curvature * 0.2)

    # 2. The Frontier Pillar (v5.0 - The Great Unknown)
    manifold_density = len(log_ors) / (np.max(log_ors) - np.min(log_ors) + 1e-6)
    frontier_signal = burden_intensity * (1.0 / (1.0 + manifold_density))
    
    # 3. Exergy Audit (Thermodynamic Research Efficiency)
    total_patients = sum(sample_sizes)
    research_exergy = (entropy_reduction * 100) / (np.log10(total_patients + 1) + 1e-6)

    return {
        "review": str(review_id),
        "analysis": first_analysis,
        "study_count": int(len(log_ors)),
        "total_patients": int(total_patients),
        "ricci_stability": round(float(ricci_stability), 3),
        "frontier_signal": round(float(frontier_signal), 3),
        "research_exergy": round(float(research_exergy), 3),
        "frontier_status": "EXPLORATORY" if frontier_signal > 0.6 else "MAPPED",
        "integrity_multiplier": round(float(2.0 + (0.5 if frontier_signal > 0.6 else 0)), 3),
    }

def main(data_dir=DATA_DIR, output_path=OMEGA_RESULTS_PATH):
    csv_files = list_csv_files(data_dir)
    all_results = []
    skipped = []
    print(f"Deploying Omega Engine v5.0 on {len(csv_files)} datasets...")
    
    for f in csv_files:
        try:
            df = pd.read_csv(f)
            res = run_omega_engine(df, f.stem)
            if res:
                all_results.append(res)
            else:
                skipped.append({"review": f.stem, "error": "insufficient_valid_rows"})
        except (OSError, UnicodeDecodeError, ValueError, pd.errors.ParserError) as exc:
            skipped.append({"review": f.stem, "error": str(exc)})

    output_path.write_text(json.dumps(all_results, indent=2), encoding="utf-8")
    print(f"v5.0 Omega Deployment complete. Results in {output_path}")
    print(f"Processed {len(all_results)} datasets; skipped {len(skipped)}.")
    if skipped:
        first_failure = skipped[0]
        print(f"First skipped dataset: {first_failure['review']} ({first_failure['error']})")
    return all_results, skipped

if __name__ == "__main__":
    main()
