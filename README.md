# Maritime and Rail Integration: Container Flow Shifts Across 49 Economies (2019–2022)
### CS 4379G — Data Analysis & Visualization | Final Project | Spring 2026

**Research Question:** How did container trade volumes and transport mode patterns shift across 49 OECD and ITF partner economies between 2019 and 2022 — and does a country's liner shipping connectivity predict its freight throughput?

---

## Project Overview

This project analyzes container trade volumes, transport mode patterns, and shipping network connectivity across **49 economies spanning Europe (37), Asia (7), the Americas (4), and Oceania (1)**, sourced from the OECD International Transport Forum (ITF) framework. While European countries dominate by count, the United States, Korea, and Japan lead the dataset by total TEU volume. The 2019–2022 window captures pre-pandemic conditions, the acute COVID-19 shock, and partial recovery, making it possible to identify which countries and transport modes proved most resilient.

The final deliverable is an interactive Streamlit dashboard with five views:
- **Global Map** — choropleth of container volume with shipping lane overlay
- **Connectivity vs. Throughput** — LSCI regression analysis
- **Mode Shift** — maritime vs. rail TEU share over time
- **Country Trends** — multi-country line chart comparison
- **Resilience Analysis** — which countries recovered their 2019 volume by 2022

---

## Datasets

| Dataset | Source | Notes |
|---|---|---|
| Global Container Transportation | [Kaggle](https://www.kaggle.com/datasets/datapsych212/global-container-transportation-datset) | 624 rows, 49 countries, 2019–2022, TEU and Tonnes |
| UNCTAD Liner Shipping Connectivity Index (LSCI) | [UNCTAD Data Centre](https://unctadstat.unctad.org/datacentre/dataviewer/US.LSCI) | 14,651 rows, 191 economies, Q1 2006–Q4 2025 |
| Global Shipping Lanes GeoJSON | [Zenodo (Benden, 2022)](https://doi.org/10.5281/zenodo.6361763) | Major / Middle / Minor lane classification |

Raw data files are stored in `data/raw/` and are **not tracked by git** (see `.gitignore`). Download instructions are below.

---

## Repository Structure

```
global-freight-analysis/
├── data/
│   ├── raw/                        # Raw downloaded files (not in git)
│   │   ├── Container Transporty.csv
│   │   ├── US.LSCI_*.csv
│   │   └── Shipping-Lanes-main/    # GeoJSON from Zenodo
│   └── processed/                  # Cleaned and joined outputs
│       ├── container_clean.csv
│       ├── lsci_annual.csv
│       └── container_lsci_joined.csv
├── notebooks/
│   ├── 01_data_loading.ipynb
│   ├── 02_cleaning.ipynb
│   ├── 03_eda.ipynb
│   └── milestone2_supply_chain_eda.ipynb
├── dashboard/
│   └── app.py                      # Streamlit dashboard (main entry point)
├── narrative/
│   └── final_narrative.md          # Final written narrative
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd global-freight-analysis
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Download raw data files

The raw data files are not tracked in git. Place them at the paths below:

| File | Destination |
|---|---|
| `Container Transporty.csv` (Kaggle) | `data/raw/Container Transporty.csv` |
| `US.LSCI_*.csv` (UNCTAD) | `data/raw/US.LSCI_<date>.csv` |
| Shipping Lanes GeoJSON (Zenodo, unzipped) | `data/raw/Shipping-Lanes-main/data/Shipping_Lanes_v1.geojson` |

### 5. Run the data pipeline (optional — processed files are included)

```bash
jupyter notebook notebooks/02_cleaning.ipynb
jupyter notebook notebooks/03_eda.ipynb
```

### 6. Launch the dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will open at `http://localhost:8501`.

---

## Key Findings

1. **Freight is concentrated.** The top 10 countries account for the majority of observed TEU. The dataset skews heavily toward European and high-income economies.

2. **Maritime dominates.** Maritime transport maintained 88–90% of TEU throughout 2019–2022. Rail grew modestly from ~10% to ~12%, driven primarily by European corridor traffic.

3. **LSCI predicts throughput (R² = 0.882).** A log-log regression between average LSCI score and total maritime TEU across 33 matched countries yields R² = 0.882 (p < 0.0001), confirming that liner shipping connectivity is a strong predictor of freight volume.

4. **Recovery was uneven.** Of 30 countries with both 2019 and 2022 maritime TEU data, 17 recovered to pre-pandemic levels and 13 remained below. Recovery correlated more with demand-side factors than with LSCI connectivity.

---

## Dependencies

See `requirements.txt`. Key packages:

- `streamlit >= 1.24`
- `plotly >= 5.15`
- `pandas >= 2.0`
- `numpy >= 1.24`
- `scipy >= 1.10`
- `geopandas >= 0.13`

---

## Academic Integrity Note

This project was completed individually for CS 4379G (Spring 2026) in accordance with the course Academic Honor Code.
