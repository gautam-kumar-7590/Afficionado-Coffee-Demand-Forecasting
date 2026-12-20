# Data-Driven Forecasting & Peak Demand Prediction for Afficionado Coffee Roasters

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi&logoColor=black)
![Prophet](https://img.shields.io/badge/Prophet-Forecasting-0A66C2)
![statsmodels](https://img.shields.io/badge/statsmodels-Holt%20%7C%20ARIMA-4B8BBE)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Gradient%20Boosting-F7931E?logo=scikitlearn&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Charts-3F4F75?logo=plotly&logoColor=white)

**Live app:** [Open the Streamlit dashboard](https://gautam-kumar-7590-afficionado-coffee-demand-forecast-app-tbvc5k.streamlit.app/)

## Overview

This project turns Afficionado Coffee Roasters' transaction history into **store-level demand forecasts and peak-hour predictions**. It compares six forecasting models (Naive, 7-day Moving Average, Holt exponential smoothing, ARIMA, Prophet and Gradient Boosting), validates them on rolling 30-day windows, and delivers the results through a **Streamlit web app** and a **Power BI dashboard**.

Built as part of my Data Analyst internship at **Unified Mentor**.

## Business Problem

Coffee retail demand is volatile: morning rushes create sudden spikes and midday demand varies by location. Planning currently relies on historical intuition, which is reactive and uniform across stores. Overestimating demand increases waste, and underestimating it hurts customer experience.

This project answers:

- How much will each store sell over the next 1 to 30 days?
- When does demand peak at each store?
- Which locations need more inventory or staffing?

## Dataset

| Item | Detail |
|---|---|
| Records | 149,116 transactions, 11 columns |
| Stores | Astoria, Hell's Kitchen, Lower Manhattan |
| Period | 2025 (rebuilt as 1 Jan to 30 Jun, 181 days) |
| Quality | No missing values, no duplicate rows |
| Key fields | transaction_id, transaction_time, transaction_qty, unit_price, store_location, product_category, product_type, product_detail |

**Important data notes**

- The raw file has **no date column**, only `year` and `transaction_time`. Dates were **reconstructed from transaction order** (the clock resets at the start of each new day), giving 181 days. This is an assumption.
- Transaction IDs run to 149,456 but the file has 149,116 rows, so about 340 transactions are missing.
- The raw dataset is not included in this repository.

## Tech Stack

- **Language and data:** Python, pandas, NumPy
- **Forecasting:** statsmodels (Holt, ARIMA), Prophet, scikit-learn (Gradient Boosting)
- **Visualization:** Matplotlib, Plotly, Power BI
- **App:** Streamlit
- **Version control:** Git and GitHub

## Models Comparison

MAPE (%) on the June test window (train: 1 Jan to 31 May, test: 1 to 30 Jun). Lower is better.

| Model | Astoria | Hell's Kitchen | Lower Manhattan |
|---|---|---|---|
| Naive | 13.24 | 26.68 | 13.48 |
| 7-day Moving Average | 13.20 | 23.89 | 12.58 |
| Holt (exponential smoothing) | **11.98** | 23.98 | **11.72** |
| ARIMA (1,1,1) | 12.22 | 23.84 | 12.78 |
| Prophet | 14.30 | **14.03** | 13.99 |
| Gradient Boosting | 13.68 | 28.61 | 14.84 |

No single model wins everywhere. Holt is best at Astoria and Lower Manhattan, and Prophet cuts Hell's Kitchen's error by about 40% compared with the other models.

## Challenges

| Challenge | How it was handled |
|---|---|
| No date column in the raw data | Rebuilt dates from the daily clock reset (180 resets, 181 days) and documented it as an assumption |
| Hell's Kitchen is much harder to forecast | Tested Prophet across 3 rolling windows; it beat Holt in all 3 |
| Gradient Boosting cannot extrapolate an upward trend | Kept it in the comparison and documented why it ranks last |
| Only 6 months of data | No yearly seasonality is modelled; the forecast assumes the current trend continues |
| Single test window can mislead | Added rolling validation across 3 windows |
| About 340 transaction IDs missing | Documented in the Data Notes tab of the app |

## Final Performance

Best model per store, validated across 3 rolling 30-day windows, with the July 2025 forecast (80% prediction interval):

| Store | Model | Validated MAPE | July forecast | Worst to best case | Peak-hour capture |
|---|---|---|---|---|---|
| Astoria | Holt | 13.1% | $59,977 | $50,937 to $69,139 | 46.7% |
| Hell's Kitchen | Prophet | 17.1% | $62,785 | $53,327 to $72,122 | 60.0% |
| Lower Manhattan | Holt | 14.6% | $55,480 | $42,294 to $68,712 | 51.1% |

Forecast accuracy (100 minus MAPE) is roughly 83% to 87%. Lower Manhattan has the widest range (about plus or minus 24%), so it is the least certain store for July.

![Astoria July revenue forecast](<Astoria, July Revenue Forecast.png>)

## Key Insights

- **Strong upward trend:** daily revenue per store roughly doubles from about $800 in January to $1,800 or more by June, and all three stores rise together.
- **Weak weekly pattern:** weekday revenue totals sit between about $97K and $102K, so day-to-day swings are mostly noise.
- **Morning rush:** 8 to 10 am is the peak at every store, with a sharp drop after 11 am.
- **Store profiles:** Hell's Kitchen has the sharpest morning peak, Lower Manhattan nearly stops after 6 pm, and Astoria stays steady all afternoon.
- **Categories:** Coffee leads (about $270K), followed by Tea (about $196K), Bakery and Drinking Chocolate.
- **Stores are similar in total revenue** (about $230K to $237K each), so the differences are in timing, not size.

![Daily revenue by store](<Daily Revenue By Store.png>)

![Hourly demand by store](<Hourly Demand By Store.png>)

## Deliverables

- **Streamlit app** (`app.py`): store selector, revenue or quantity toggle, forecast horizon slider, KPI row, and six tabs (Sales Forecast, Hourly Demand, Model Comparison, Scenarios, Category Demand, Data Notes)
- **Power BI dashboard** (`AFFICIONADO COFFEE ROASTERS Dashboard.pbix`): two pages covering forecast and scenarios, and categories and hourly demand
- **Notebook** (`CodeFile.ipynb`): data checks, date reconstruction, modelling, validation and forecasts
- **Forecast outputs:** `forecast_daily.csv`, `forecast_hourly.csv`, `forecast_category.csv`, `forecast_all_models.csv`, `scenarios.csv`, `model_results.csv`, `kpis.json`

![Power BI page 1: forecast and scenarios](<Screenshot (3947).png>)

![Power BI page 2: categories and hourly demand](<Screenshot (3946).png>)

## How to Run

1. Clone the repository and open the folder:

   ```
   git clone https://github.com/gautam-kumar-7590/Afficionado-Coffee-Demand-Forecasting.git
   cd Afficionado-Coffee-Demand-Forecasting
   ```

2. Install the requirements:

   ```
   pip install pandas numpy matplotlib plotly streamlit statsmodels prophet scikit-learn
   ```

3. Launch the Streamlit app (all forecast files are included):

   ```
   python -m streamlit run app.py
   ```

4. To re-run the analysis, place the raw transactions CSV in the project folder and run `CodeFile.ipynb` from top to bottom.

## Author

**Gautam Kumar**
GitHub: [gautam-kumar-7590](https://github.com/gautam-kumar-7590) | LinkedIn: [GautamKumarKanojia](https://www.linkedin.com/in/GautamKumarKanojia)
