# When Better Forecasts Do Not Mean Better Event Detection in Shared E-Scooter Systems

Code accompanying the article:

> [Author(s)]. "When Better Forecasts Do Not Mean Better Event Detection in Shared E-Scooter Systems." *Pamukkale University Journal of Engineering Sciences*, [year]. DOI: [article DOI]

The study compares continuous NetFlow forecasting (Random Forest, LightGBM, XGBoost and lag-based benchmarks) with the detection of critical imbalance events in Chicago's shared e-scooter system, using hourly Community Area data from May 2022 to December 2025.

Archived version: [Zenodo DOI]

## Data

Trip records come from the City of Chicago Data Portal, dataset **E-Scooter Trips** (identifier `2i5w-ykuw`):
https://data.cityofchicago.org/d/2i5w-ykuw

The data used in the article were downloaded on 26 September 2026 through the Socrata Open Data API (SODA). The raw and processed data are not stored in this repository because of their size. Running `00_download_data.ipynb` downloads the raw data into `data/raw/`, and the following notebooks rebuild every processed file. Because the portal is updated over time, a new download may differ slightly from the version used in the article.

## Repository structure

```
Chicago_e_scooter/
├── notebooks/
│   ├── 00_download_data.ipynb
│   ├── 01_data_audit_cleaning.ipynb
│   ├── 02_spatiotemporal_eda.ipynb
│   ├── 03_netflow_forecasting.ipynb
│   └── 04_critical_event_prediction.ipynb
├── scripts/
│   ├── revision_event_rates.py
│   ├── revision_figures.py
│   └── graphical_abstract.py
├── outputs/
│   ├── tables/        # Excel and CSV result tables
│   └── figures/       # Figures (PNG and PDF)
├── data/              # Created by the notebooks; not tracked by git
│   ├── raw/
│   ├── interim/
│   └── processed/
├── requirements.txt
└── README.md
```

## Workflow

Run the notebooks in order. Each one reads the files written by the previous ones.

| Step | Notebook | Main input | Main output |
| --- | --- | --- | --- |
| 0 | `00_download_data.ipynb` | Chicago Data Portal (SODA API) | Monthly raw trip files in `data/raw/` |
| 1 | `01_data_audit_cleaning.ipynb` | `data/raw/` | `data/processed/chicago_escooter_clean.parquet`, `outputs/tables/phase0_data_audit.xlsx` |
| 2 | `02_spatiotemporal_eda.ipynb` | `chicago_escooter_clean.parquet` | `data/processed/chicago_community_hourly_flow.parquet`, `outputs/tables/phase2_spatiotemporal_eda.xlsx` |
| 3 | `03_netflow_forecasting.ipynb` | `chicago_community_hourly_flow.parquet` | `chicago_netflow_modeling_panel.parquet`, `netflow_validation_predictions_2024.parquet`, `netflow_test_predictions_2025.parquet` |
| 4 | `04_critical_event_prediction.ipynb` | Panel and prediction files from steps 2–3 | `outputs/tables/phase4_critical_event_prediction.xlsx`, figures in `outputs/figures/` |

The scripts in `scripts/` were added during the revision. Run them from the project root after step 4:

| Script | Purpose |
| --- | --- |
| `revision_event_rates.py` | Critical-event prevalence under historical and same-year thresholds (Table [X]) |
| `revision_figures.py` | Figures 1–3 with numerical labels |
| `graphical_abstract.py` | Graphical abstract |

## Correspondence with the article

| Article | Source |
| --- | --- |
| Table 2 (yearly demand and imbalance) | `02_spatiotemporal_eda.ipynb` → `phase2_spatiotemporal_eda.xlsx` |
| Table 3 (continuous forecasting performance) | `03_netflow_forecasting.ipynb` |
| Tables 4–8 (forecast-derived and direct event detection, upper tail, SHAP) | `04_critical_event_prediction.ipynb` → `phase4_critical_event_prediction.xlsx` |
| Table [X] (event prevalence) | `scripts/revision_event_rates.py` |
| Figures 1–3 | `scripts/revision_figures.py` |
| Graphical abstract | `scripts/graphical_abstract.py` |

## Environment

The analyses were run with Python 3.9.1 on macOS (MacBook Pro 16-inch 2019, 2.6 GHz 6-core Intel Core i7, 16 GB RAM). Random seeds are fixed at 42.

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook
```

LightGBM on macOS may require OpenMP (`brew install libomp`).

## Citation

If you use this code, please cite the article above.

## License

MIT License