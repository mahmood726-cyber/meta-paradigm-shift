# -*- coding: utf-8 -*-
import json
from pathlib import Path
import numpy as np

def update_dashboard():
    dashboard_path = Path(r"C:\Projects\meta-paradigm-shift\dashboard\index.html")
    results_path = Path(r"C:\Projects\meta-paradigm-shift\v5_omega_results.json")
    
    if not results_path.exists():
        print("Results not found.")
        return
        
    results = json.loads(results_path.read_text())
    
    # Calculate v5.0 Omega aggregate metrics
    exploratory_zones = len([r for r in results if r["frontier_status"] == "EXPLORATORY"])
    mean_exergy = np.mean([r["research_exergy"] for r in results])
    mean_ricci = np.mean([r["ricci_stability"] for r in results])
    mean_integrity = np.mean([r["integrity_multiplier"] for r in results])
    
    # Update HTML
    html = dashboard_path.read_text(encoding="utf-8")
    
    # Update global stats
    html = html.replace('<div class="stat-num">5</div>', '<div class="stat-num">6</div>')
    
    # Add 6th Pillar Card to the grid
    # (Using simple string replace to avoid unicode issues in script string)
    frontier_card = '    <div class="card">\n      <div class="method-icon">??</div>\n      <h3>Frontier Mapping</h3>\n      <p>Identifies high-burden clinical zones with zero manifold density. Prioritizes exploration over gap-filling.</p>\n      <div><span class="badge" style="background:rgba(245,158,11,0.1); color:#f59e0b; border-color:rgba(245,158,11,0.2);">Frontier</span></div>\n    </div>'
    
    if '</div>\n\n  <div class="superiority-box"' in html:
        html = html.replace('</div>\n\n  <div class="superiority-box"', frontier_card + '\n  </div>\n\n  <div class="superiority-box"')

    # Inject Exergy Audit Box
    exergy_html = f'''
  <div class="superiority-box" style="border-color: #f59e0b; margin-top: 24px; background: rgba(245, 158, 11, 0.05);">
    <div>
      <h2 class="superiority-title" style="color: #f59e0b;">Exergy Audit & Frontier Discovery (v5.0)</h2>
      <p class="superiority-desc">The Exergy Audit measures the thermodynamic efficiency of research work. Frontier Mapping directs exploratory probes into clinical voids where evidence is non-existent.</p>
    </div>
    <div class="metrics-grid">
      <div class="metric-card" style="border-color: #f59e0b;">
        <div class="metric-val" style="color: #f59e0b;">{exploratory_zones}</div>
        <div class="metric-label">Frontier Zones Discovered</div>
      </div>
      <div class="metric-card" style="border-color: #f59e0b;">
        <div class="metric-val" style="color: #f59e0b;">{round(mean_exergy, 2)}%</div>
        <div class="metric-label">Mean Research Exergy</div>
      </div>
      <div class="metric-card" style="border-color: #f59e0b;">
        <div class="metric-val" style="color: #f59e0b;">{round(mean_ricci * 100, 1)}%</div>
        <div class="metric-label">Manifold Ricci-Stability</div>
      </div>
      <div class="metric-card" style="border-color: #f59e0b;">
        <div class="metric-val" style="color: #f59e0b;">Omega</div>
        <div class="metric-label">Synthesis Status</div>
      </div>
    </div>
  </div>
'''
    if '<div class="truthcert-banner">' in html:
        html = html.replace('<div class="truthcert-banner">', exergy_html + '  <div class="truthcert-banner">')
    
    dashboard_path.write_text(html, encoding="utf-8")
    print(f"Dashboard updated to v5.0: Frontiers={exploratory_zones}, Exergy={mean_exergy}")

if __name__ == "__main__":
    update_dashboard()
