import html
import json
from datetime import date

import numpy as np

try:
    from .project_support import DASHBOARD_PATH, OMEGA_RESULTS_PATH, STRESS_RESULTS_PATH, TRUTH_CERT_PATH
except ImportError:
    from project_support import DASHBOARD_PATH, OMEGA_RESULTS_PATH, STRESS_RESULTS_PATH, TRUTH_CERT_PATH

METHOD_CARDS = [
    {
        "icon": "CL",
        "title": "Distribution Clustering",
        "description": "Non-parametric clustering discovers natural evidential groupings without forcing a single pooled estimate.",
        "badge": "Non-Parametric",
    },
    {
        "icon": "TD",
        "title": "Topological Analysis",
        "description": "Persistent structure analysis tracks loops and voids that classical heterogeneity summaries collapse.",
        "badge": "Geometric",
    },
    {
        "icon": "IG",
        "title": "Info-Theoretic Updates",
        "description": "Entropy reduction metrics highlight studies that materially change the evidence manifold.",
        "badge": "Entropy-Based",
    },
    {
        "icon": "RS",
        "title": "Resampling/Permutation",
        "description": "Permutation-based probes preserve raw event structure instead of assuming a pooled parametric model.",
        "badge": "Resampling",
    },
    {
        "icon": "GT",
        "title": "Global Transportability",
        "description": "Covariate-aware transport checks map evidence into external populations without pretending universality.",
        "badge": "Transportability",
    },
    {
        "icon": "FM",
        "title": "Frontier Mapping",
        "description": "Highlights high-burden zones with sparse manifold coverage and keeps them explicit instead of faking certainty.",
        "badge": "Frontier",
    },
]


def load_json(path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def render_method_cards():
    cards = []
    for card in METHOD_CARDS:
        cards.append(
            f"""
    <div class="card">
      <div class="method-icon">{html.escape(card["icon"])}</div>
      <h3>{html.escape(card["title"])}</h3>
      <p>{html.escape(card["description"])}</p>
      <div><span class="badge">{html.escape(card["badge"])}</span></div>
    </div>""".rstrip()
        )
    return "\n".join(cards)


def render_stress_rows(stress_results):
    if not stress_results:
        return """
        <tr>
          <td colspan="6">Stress results not available yet.</td>
        </tr>""".strip()

    rows = []
    for result in stress_results:
        verdict = str(result.get("verdict", "Unknown"))
        verdict_class = "verdict-resolved" if verdict.lower() == "resolved" else "verdict-stable"
        verdict_label = "RESOLVED" if verdict.lower() == "resolved" else "STABLE"
        rows.append(
            f"""
        <tr>
          <td>{html.escape(str(result.get("review", "unknown")))}</td>
          <td>{html.escape(str(result.get("analysis", "unknown")))}</td>
          <td>{int(result.get("study_count", 0))}</td>
          <td>{float(result.get("variance", 0.0)):.3f}</td>
          <td>{float(result.get("void_signal", 0.0)):.3f}</td>
          <td class="{verdict_class}">{verdict_label}</td>
        </tr>""".rstrip()
        )
    return "\n".join(rows)


def build_dashboard_context(results_path=OMEGA_RESULTS_PATH, stress_results_path=STRESS_RESULTS_PATH, truth_cert_path=TRUTH_CERT_PATH):
    results = load_json(results_path, [])
    if not results:
        raise FileNotFoundError(f"No Omega results found at {results_path}")

    stress_results = load_json(stress_results_path, [])
    truth_cert = load_json(truth_cert_path, {})
    anchor = truth_cert.get("claims", {}).get("anchor_datasets", {}).get("ihme_sdi", {})
    anchor_hash = anchor.get("hash")
    return {
        "results": results,
        "stress_results": stress_results,
        "truth_cert": truth_cert,
        "datasets_benchmarked": len(results),
        "exploratory_zones": sum(1 for item in results if item.get("frontier_status") == "EXPLORATORY"),
        "mean_exergy": float(np.mean([item["research_exergy"] for item in results])),
        "mean_ricci": float(np.mean([item["ricci_stability"] for item in results])),
        "mean_integrity": float(np.mean([item["integrity_multiplier"] for item in results])),
        "mean_study_count": float(np.mean([item.get("study_count", 0) for item in results])),
        "anchor_status": str(anchor.get("status", "missing")).upper(),
        "anchor_hash": anchor_hash[:12] if anchor_hash else "missing",
        "anchor_path": str(anchor.get("path", "not available")),
        "audit_log_entries": len(truth_cert.get("audit_log", [])),
    }


def build_dashboard_html(context):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Meta-Paradigm Shift Dashboard</title>
<style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#020617;color:#f1f5f9;font-family:system-ui,-apple-system,sans-serif;min-height:100vh;padding:40px 20px}}
.container{{max-width:1200px;margin:0 auto}}
h1{{font-size:32px;font-weight:800;background:linear-gradient(135deg,#60a5fa,#f59e0b);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-bottom:8px}}
.subtitle{{font-size:14px;color:#94a3b8;margin-bottom:32px;line-height:1.6}}
.stats{{display:flex;gap:24px;margin-bottom:32px;flex-wrap:wrap}}
.stat{{background:#0f172a;border:1px solid #1e293b;border-radius:12px;padding:16px 24px;text-align:center;flex:1;min-width:180px}}
.stat-num{{font-size:28px;font-weight:800;color:#60a5fa}}
.stat-label{{font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:0.1em;margin-top:4px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:24px}}
.card{{background:rgba(15,23,42,0.72);border:1px solid rgba(30,41,59,0.5);border-radius:24px;padding:32px;display:flex;flex-direction:column}}
.method-icon{{font-size:18px;font-weight:800;letter-spacing:0.08em;color:#f59e0b;margin-bottom:18px}}
.card h3{{font-size:18px;font-weight:700;color:#f8fafc;margin-bottom:12px}}
.card p{{font-size:13px;color:#94a3b8;line-height:1.6;margin-bottom:20px;flex-grow:1}}
.badge{{display:inline-block;padding:4px 12px;border-radius:12px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;background:rgba(245,158,11,0.1);color:#f59e0b;border:1px solid rgba(245,158,11,0.2)}}
.section-box,.stress-test{{margin-top:40px;background:rgba(15,23,42,0.72);border-radius:24px;padding:36px;border:1px solid #1e293b}}
.section-box{{display:grid;grid-template-columns:1fr 1.4fr;gap:32px;align-items:center}}
@media (max-width: 768px) {{ .section-box {{ grid-template-columns:1fr; }} }}
.section-title{{font-size:24px;font-weight:800;color:#f8fafc;margin-bottom:16px}}
.section-desc{{font-size:14px;color:#94a3b8;line-height:1.6}}
.metrics-grid{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}
.metric-card{{background:#020617;padding:20px;border-radius:16px;border:1px solid #1e293b}}
.metric-val{{font-size:20px;font-weight:800;color:#10b981;margin-bottom:4px}}
.metric-label{{font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:0.1em}}
.stress-test h2{{font-size:24px;font-weight:800;color:#ef4444;margin-bottom:20px}}
.stress-table{{width:100%;border-collapse:collapse;margin-top:20px}}
.stress-table th{{text-align:left;font-size:10px;color:#64748b;text-transform:uppercase;letter-spacing:0.1em;padding-bottom:12px}}
.stress-table td{{padding:12px 8px 12px 0;border-top:1px solid #1e293b;font-size:13px;vertical-align:top}}
.verdict-resolved{{color:#10b981;font-weight:800}}
.verdict-stable{{color:#3b82f6;font-weight:800}}
.truthcert-banner{{margin-top:40px;background:linear-gradient(90deg,rgba(16,185,129,0.1),transparent);border-left:4px solid #10b981;padding:20px;border-radius:0 12px 12px 0}}
.truthcert-banner h4{{color:#10b981;font-size:14px;margin-bottom:8px}}
.truthcert-banner p{{font-size:12px;color:#94a3b8;line-height:1.6}}
footer{{margin-top:48px;padding-top:32px;border-top:1px solid #1e293b;text-align:center;font-size:11px;color:#475569}}
</style>
</head>
<body>
<div class="container">
  <h1>Meta-Paradigm Shift</h1>
  <p class="subtitle">Data-backed Omega output over Pairwise70 exports. Re-running the updater fully rebuilds this dashboard instead of stacking duplicate sections into the HTML.</p>

  <div class="stats">
    <div class="stat"><div class="stat-num">{context["datasets_benchmarked"]}</div><div class="stat-label">Datasets Benchmarked</div></div>
    <div class="stat"><div class="stat-num">{len(METHOD_CARDS)}</div><div class="stat-label">Novel Methods</div></div>
    <div class="stat"><div class="stat-num">{len(context["stress_results"])}</div><div class="stat-label">Stress Cases Reviewed</div></div>
    <div class="stat"><div class="stat-num">{context["mean_integrity"]:.2f}x</div><div class="stat-label">Mean Integrity Multiplier</div></div>
  </div>

  <div class="grid">
{render_method_cards()}
  </div>

  <div class="section-box" style="border-color:#f59e0b;background:rgba(245,158,11,0.05);">
    <div>
      <h2 class="section-title" style="color:#f59e0b;">Exergy Audit & Frontier Discovery (v5.0)</h2>
      <p class="section-desc">This section is derived from the current <code>v5_omega_results.json</code> file only. No manual HTML replacement survives a rebuild.</p>
    </div>
    <div class="metrics-grid">
      <div class="metric-card" style="border-color:#f59e0b;"><div class="metric-val" style="color:#f59e0b;">{context["exploratory_zones"]}</div><div class="metric-label">Frontier Zones</div></div>
      <div class="metric-card" style="border-color:#f59e0b;"><div class="metric-val" style="color:#f59e0b;">{context["mean_exergy"]:.2f}%</div><div class="metric-label">Mean Research Exergy</div></div>
      <div class="metric-card" style="border-color:#f59e0b;"><div class="metric-val" style="color:#f59e0b;">{context["mean_ricci"] * 100:.1f}%</div><div class="metric-label">Mean Ricci Stability</div></div>
      <div class="metric-card" style="border-color:#f59e0b;"><div class="metric-val" style="color:#f59e0b;">{context["mean_study_count"]:.1f}</div><div class="metric-label">Mean Studies Per Review</div></div>
    </div>
  </div>

  <div class="stress-test">
    <h2>High-Heterogeneity Stress Test</h2>
    <p class="section-desc">Rows come directly from <code>stress_test_results.json</code> and are rebuilt on every update.</p>
    <table class="stress-table">
      <thead>
        <tr>
          <th>Review ID</th>
          <th>Analysis</th>
          <th>Studies</th>
          <th>Variance</th>
          <th>Void Signal</th>
          <th>Verdict</th>
        </tr>
      </thead>
      <tbody>
{render_stress_rows(context["stress_results"])}
      </tbody>
    </table>
  </div>

  <div class="truthcert-banner">
    <h4>TruthCert Anchor State</h4>
    <p>Anchor status: {html.escape(context["anchor_status"])}. Anchor hash prefix: {html.escape(context["anchor_hash"])}. Anchor path: {html.escape(context["anchor_path"])}.</p>
    <p>Audit log entries: {context["audit_log_entries"]}. Comparator output is expected to fail closed when no validated external baseline is supplied.</p>
  </div>

  <footer>
    Meta-Paradigm Shift · Updated {date.today().isoformat()} · Clean rebuild mode
  </footer>
</div>
</body>
</html>
"""


def update_dashboard(dashboard_path=DASHBOARD_PATH, results_path=OMEGA_RESULTS_PATH, stress_results_path=STRESS_RESULTS_PATH, truth_cert_path=TRUTH_CERT_PATH):
    context = build_dashboard_context(
        results_path=results_path,
        stress_results_path=stress_results_path,
        truth_cert_path=truth_cert_path,
    )
    dashboard_path.parent.mkdir(parents=True, exist_ok=True)
    dashboard_path.write_text(build_dashboard_html(context), encoding="utf-8")
    print(
        f"Dashboard updated to v5.0: "
        f"datasets={context['datasets_benchmarked']}, "
        f"frontiers={context['exploratory_zones']}, "
        f"exergy={context['mean_exergy']:.2f}"
    )
    return dashboard_path


if __name__ == "__main__":
    update_dashboard()
