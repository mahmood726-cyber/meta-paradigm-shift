<!-- sentinel:skip-file — hardcoded paths are fixture/registry/audit-narrative data for this repo's research workflow, not portable application configuration. Same pattern as push_all_repos.py and E156 workbook files. -->

# Meta-Paradigm Shift: Re-imagining Evidence Synthesis

Re-imagining meta-analysis from scratch using the Pairwise70 dataset, explicitly discarding traditional methods like statistical pooling, heterogeneity metrics ($I^2/\tau^2$), publication bias tests, and meta-regression.

## Methodologies
1. **Empirical Distribution & Clustering**: Non-parametric Dirichlet Process clustering of study outcomes.
2. **Topological Data Analysis (TDA)**: Persistent homology on study geometries in high-dimensional space.
3. **Information-Theoretic Updates**: Entropy reduction and information gain ranking for evidence contribution.
4. **Resampling/Permutation**: Raw-data permutation across study boundaries for overall significance.
5. **Global Transportability Mapping**: Multi-dimensional alignment of evidence with IHME, WHO, and World Bank covariates to project local real-world impact.

## Data Lakehouse Integration
This project integrates covariates from:
- **IHME Data Lakehouse**: `C:\Projects\ihme-data-lakehouse\datasets\` (GBD 2023, SDI, Population)
- **WHO Data Lakehouse**: `C:\Projects\who-data-lakehouse\datasets\` (GHO, GHED)
- **World Bank Data Lakehouse**: `C:\Projects\wb-data-lakehouse\datasets\` (WDI)

## Pipeline
- **E156 Protocol**: Located in `C:\E156\rewrite-workbook.txt`
- **TruthCert**: Managed via `src/truth_cert.py`
- **Dashboard**: Interactive HTML served at [mahmood726-cyber.github.io/meta-paradigm-shift/](https://mahmood726-cyber.github.io/meta-paradigm-shift/)

## Installation
```bash
pip install -r requirements.txt
# Optional: the headless dashboard check (src/check_dashboard.py) also needs a browser
pip install pytest playwright
playwright install chromium
```

## Verification
```bash
python -m pytest -q
python src/main.py
python src/stress_test.py
python src/comparator.py
python src/update_dashboard.py
python src/truth_cert.py
```
