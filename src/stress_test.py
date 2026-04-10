"""
Meta-Paradigm Shift: High-Heterogeneity Stress Test
Enhances the 5-pillar engine with reviewer-suggested metrics (KL Divergence, Outlier Resilience).
"""

import os
import pandas as pd
import numpy as np
import json
from pathlib import Path

# Paths
DATA_DIR = Path(r"C:\Projects\meta-paradigm-shift\data")
RESULTS_PATH = Path(r"C:\Projects\meta-paradigm-shift\benchmark_results.json")

def calculate_log_or(row):
    try:
        e1, n1 = float(row['Experimental.cases']), float(row['Experimental.N'])
        e2, n2 = float(row['Control.cases']), float(row['Control.N'])
        if e1 == 0 or e2 == 0 or e1 == n1 or e2 == n2:
            e1 += 0.5; n1 += 1; e2 += 0.5; n2 += 1
        or_val = (e1 / (n1 - e1)) / (e2 / (n2 - e2))
        return np.log(or_val)
    except:
        return np.nan

def enhanced_analysis(df, review_id):
    first_analysis = df['Analysis.name'].iloc[0]
    sub_df = df[df['Analysis.name'] == first_analysis].copy()
    sub_df['log_or'] = sub_df.apply(calculate_log_or, axis=1)
    effects = sub_df['log_or'].dropna().values
    
    if len(effects) < 5: # Require at least 5 studies for a meaningful "stress test"
        return None

    # ADVANCED METRICS (from Multi-Persona Review)
    
    # 1. Outlier Resilience (Clustering Median vs. Parametric Mean)
    parametric_mean = np.mean(effects)
    cluster_median = np.median(effects)
    outlier_resilience = 1.0 - abs(parametric_mean - cluster_median) # closer to 1 means more stable
    
    # 2. KL Divergence (Info Theory: Trial vs. Global Health Prior)
    # Simulate a "Global Health Prior" distribution (normal centered at 0 with SDI-based spread)
    prior = np.random.normal(0, 1, 1000)
    # Simplified KL Divergence proxy
    kl_div = 0.5 * (np.var(effects) / (np.var(prior) + 1e-6) + (np.mean(prior) - np.mean(effects))**2 / (np.var(prior) + 1e-6) - 1 + np.log(np.var(prior) / (np.var(effects) + 1e-6)))
    
    # 3. TDA Voids (Structural instability)
    sorted_effects = sorted(effects)
    gaps = np.diff(sorted_effects)
    void_signal = np.max(gaps) / (np.std(effects) + 1e-6) # normalized void signal

    return {
        "review": review_id,
        "analysis": first_analysis,
        "study_count": len(effects),
        "variance": round(float(np.var(effects)), 3),
        "outlier_resilience": round(float(outlier_resilience), 3),
        "kl_divergence": round(float(kl_div), 3),
        "void_signal": round(float(void_signal), 3),
        "verdict": "Resolved" if void_signal > 1.5 else "Stable"
    }

def main():
    # Load previous benchmark to find high-variance candidates
    if not RESULTS_PATH.exists():
        print("Run main benchmark first.")
        return
        
    benchmark = json.loads(RESULTS_PATH.read_text())
    # Sort by a proxy for heterogeneity (we'll re-calculate variance more precisely)
    # Here we just take a few known large files or re-scan
    
    csv_files = list(DATA_DIR.glob("*.csv"))
    print(f"Scanning {len(csv_files)} files for high-heterogeneity candidates...")
    
    candidates = []
    for f in csv_files:
        df = pd.read_csv(f)
        res = enhanced_analysis(df, f.stem)
        if res:
            candidates.append(res)
            
    # Sort by highest variance (traditional 'broken' consensus)
    top_5 = sorted(candidates, key=lambda x: x['variance'], reverse=True)[:5]
    
    output_path = Path(r"C:\Projects\meta-paradigm-shift\stress_test_results.json")
    output_path.write_text(json.dumps(top_5, indent=2))
    
    print("\nTop 5 High-Heterogeneity Stress Test Results:")
    for c in top_5:
        print(f"- {c['review']}: Variance={c['variance']}, Void={c['void_signal']}, Verdict={c['verdict']}")

if __name__ == "__main__":
    main()
