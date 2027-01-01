# Smart Agriculture Analytics Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB.svg)](https://www.python.org/)
[![SQLite](https://img.shields.io/badge/Database-SQLite3-003B57.svg)](https://www.sqlite.org/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B.svg)](https://streamlit.io/)
[![Scikit-learn](https://img.shields.io/badge/ML-Scikit--learn-F7931E.svg)](https://scikit-learn.org/)

An end-to-end **MIT-WPU M.Sc. Data Science & Big Data Analytics (Semester 1)** project that centralizes farm and harvest data in SQLite, performs exploratory data analysis and weather/soil correlation studies, trains a regression model for crop yield prediction, serves an interactive multi-page Streamlit dashboard, and generates multi-page PDF farm-planning reports.

## ✨ Features

- **Database & SQL Analytics (`task1_database.py`):** Builds a relational SQLite database (`smart_agri.db`) with `Farms`, `Crops`, and `HarvestRecords` tables (50 farms, 10 crops, 5,000 complete seasonal records from 2020–2024 across Kharif and Rabi) and runs SQL queries for average yield per crop, total production per farm per year, and seasonal rainfall/temperature averages.
- **Exploratory Data Analysis (`task2_eda.py`):** Loads SQLite tables into Pandas, computes average yield per crop, yield trends over years, and per-acre farm productivity, and exports Matplotlib charts (`yield_trend.png`, `avg_yield_crop.png`, `avg_yield_soil.png`, `rainfall_vs_yield.png`).
- **Crop Yield Prediction (`task3_prediction.py`):** Merges relational tables, applies one-hot encoding (`crop_name`, `soil_type`), trains a `LinearRegression` model (80/20 split), evaluates with MAE, RMSE, and R², and saves `actual_vs_predicted.png`.
- **Weather & Soil Impact Analysis (`task4_weather_soil.py`):** Computes correlations between yield and rainfall, temperature, soil pH, and fertilizer usage, and outputs crop-level environmental summary tables.
- **Interactive Streamlit Dashboard (`task5_dashboard.py`):** 5-page dark/light-themed web app featuring KPI cards, key insights, crop-filtered annual yield trends, scatter + correlation matrix views, a scenario-saving yield predictor, and CSV downloads.
- **Automated PDF Farm Planning Reports (`task6_gen_report.py`):** CLI generator accepting `--farm_id` or `--crop` to export a 3-page dark-themed PDF report with executive KPIs, climate/soil profiles, agronomic recommendations, yield trend lines, and multi-panel diagnostics.

## 📸 Screenshots & Deliverables

### Dashboard Captures (`docs/screenshots/`)
- `Dashboard Overview.jpeg` — Dashboard Overview (653,691 t total production, 1.91 t avg yield/acre, 50 farms, 10 crops)
![Dashboard Overview](docs/screenshots/Dashboard_Overview.jpeg)

- `Yield Trend.jpeg` — Yield Trends Over Years (2020–2024 with crop filter)
![Yield Trends](docs/screenshots/Yield_Trend.jpeg)
  
- `Weather & Soil Impact.jpeg` & `Weather & Soil Impact(1).jpeg` — Feature Correlation Matrix & Yield vs. Fertilizer scatter
![Weather & Soil Impact](docs/screenshots/Weather_and_Soil_Impact.jpeg)

![Weather & Soil Impact — Correlation Matrix](docs/screenshots/Weather_and_Soil_Impact(1).jpeg)
  
- `Yield Predictor.jpeg` — Crop Yield Predictor (R² = 0.864, MAE = 36.0 t, RMSE = 51.8 t)
![Crop Yield Predictor](docs/screenshots/Yield_Predictor.jpeg)
  
- `Crop Performance.jpeg` — Crop Performance Summary table
![Crop Performance Summary](docs/screenshots/Crop_Performance.jpeg)
  

### Generated Charts & Sample Reports
- `charts/yield_trend.png` — Overall average yield trend (2020–2024)
![Yield Trend Over Years](charts/yield_trend.jpeg)

- `charts/avg_yield_crop.png` — Average yield by crop type
![Average Yield by Crop Type](charts/avg_yield_crop.jpeg)

- `charts/avg_yield_soil.png` — Average yield by soil type
![Average Yield by Soil Type](charts/avg_yield_soil.jpeg)

- `charts/rainfall_vs_yield.png` — Rainfall vs. yield scatter plot
![Rainfall vs Yield](charts/rainfall_vs_yield.jpeg)

- `charts/actual_vs_predicted.png` — Linear regression actual vs. predicted fit
![Actual vs Predicted Yield](charts/actual_vs_predicted.jpeg)

- `reports/crop_cotton_report.pdf` — (Cotton, 500 records, 67.9 t avg yield)
[Cotton Crop Planning Report](reports/crop_cotton_report.pdf)

- `reports/farm_1_report.pdf` — (Green Valley Farm, 100 records, 185.1 t avg yield)
[Green Valley Farm Report (ID 1)](reports/farm_1_report.pdf)

- `reports/my_farm_report.pdf` — (Vidarbha Harvest Farm, 100 records, 199.7 t avg yield)
[Vidarbha Harvest Farm Report (ID 5)](reports/my_farm_report.pdf)

## 🛠️ Tech Stack

- **Language:** Python 3.10+
- **Database:** SQLite3
- **Data Processing:** Pandas, NumPy
- **Visualization & Reporting:** Matplotlib (`PdfPages`), Seaborn
- **Machine Learning:** Scikit-learn (`LinearRegression`, `train_test_split`, `mean_absolute_error`, `mean_squared_error`, `r2_score`)
- **Web Dashboard:** Streamlit

## 📁 Project Structure

```text
smart-agriculture-analytics-platform/
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
├── requirements.txt
├── data/
│   ├── crop_master.csv
│   ├── farm_master.csv
│   └── harvest_records_5000.csv
├── src/
│   ├── database.py
│   ├── eda.py
│   ├── prediction.py
│   ├── weather_soil.py
│   ├── dashboard.py
│   └── gen_report.py
├── charts/
│   ├── yield_trend.png
│   ├── avg_yield_crop.png
│   ├── avg_yield_soil.png
│   ├── rainfall_vs_yield.png
│   └── actual_vs_predicted.png
├── reports/
│   ├── crop_cotton_report.pdf
│   ├── farm_1_report.pdf
│   └── my_farm_report.pdf
└── docs/
    └── screenshots/
        ├── Dashboard_Overview.jpeg
        ├── Yield_Trend.jpeg
        ├── Weather_and_Soil_Impact.jpeg
        ├── Weather_and_Soil_Impact(1).jpeg
        ├── Yield_Predictor.jpeg
        └── Crop_Performance.jpeg
```

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or higher
- CSV datasets in `data/`: `crop_master.csv`, `farm_master.csv`, and `harvest_records_5000.csv`

### Installation
```bash
git clone [https://github.com/hiral1276/smart-agriculture-analytics-platform.git](https://github.com/hiral1276/smart-agriculture-analytics-platform.git)
cd smart-agriculture-analytics-platform
cp .env.example .env
pip install -r requirements.txt
```

### Run Pipeline Tasks (1–4 & 6)
```bash
mkdir -p charts reports
python src/task1_database.py
python src/task2_eda.py
python src/task3_prediction.py
python src/task4_weather_soil.py
python src/task6_gen_report.py --farm_id 1 --output reports/farm_1_report.pdf
python src/task6_gen_report.py --crop Cotton --output reports/crop_cotton_report.pdf
```

### Run Dashboard (Lab Preview Panel)
```bash
streamlit run src/task5_dashboard.py --server.port 3000 --server.address 0.0.0.0
```
> Keep `--server.port 3000 --server.address 0.0.0.0` unchanged so the lab preview panel renders properly without a `502 Bad Gateway` error.

## 🔧 Troubleshooting

- **`FileNotFoundError` for `charts/`:** Run `mkdir -p charts` before `task2_eda.py` and `task3_prediction.py`, or add `os.makedirs("charts", exist_ok=True)` inside both scripts.
- **CSV path errors in Task 1:** Confirm `farm_master.csv`, `crop_master.csv`, and `harvest_records_5000.csv` reside under `data/`.
- **Negative low-end regression outputs:** Linear regression can occasionally predict slightly negative values at very low inputs; clamp predictions with `max(0, y_pred)` as done in `task5_dashboard.py`.
- **Raw degree text in PDFs:** Replace TeX-style temperature strings (`$25.3^{\circ}C$`) in Matplotlib `fig.text()` calls with plain Unicode (`25.3 °C`).

## 📊 Measurable Outcomes

- [x] Centralized 5,000 harvest records (0 nulls) across 50 farms and 10 crops in SQLite
- [x] Generated all 4 EDA plots plus the actual-vs-predicted regression scatter plot
- [x] Achieved R² = 0.864, MAE = 36.0 t, and RMSE = 51.8 t on held-out evaluation data
- [x] Delivered an interactive Streamlit dashboard and 3-page CLI PDF report generator

## 📄 License

This project is licensed under the [MIT License](LICENSE).

## 👩‍💻 Author

**Hiralben Mokariya**
- GitHub: [hiral1276](https://github.com/hiral1276)
- LinkedIn: [Hiralben Mokariya](https://www.linkedin.com/in/hiralben-mokariya)
- Email: hiralmokariya12@gmail.com
