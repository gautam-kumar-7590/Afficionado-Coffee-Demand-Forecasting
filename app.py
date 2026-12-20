import streamlit as st
import pandas as pd
import json
import plotly.graph_objects as go

st.set_page_config(page_title="Afficionado Coffee Roasters Forecast", layout="wide")

actual = pd.read_csv("daily_actual.csv", parse_dates=["date"])
fc = pd.read_csv("forecast_daily.csv", parse_dates=["date"])
actual_q = pd.read_csv("daily_actual_qty.csv", parse_dates=["date"]).rename(columns={"qty": "revenue"})
fc_q = pd.read_csv("forecast_daily_qty.csv", parse_dates=["date"])
kpis = json.load(open("kpis.json"))

# Sidebar
st.sidebar.title("Controls")
store = st.sidebar.selectbox("Store", sorted(fc["store_location"].unique()))
metric = st.sidebar.radio("Metric", ["Revenue ($)", "Quantity (units)"])
horizon = st.sidebar.slider("Forecast horizon (days)", 1, 30, 30)

is_rev = metric == "Revenue ($)"
unit, pre = ("Revenue ($)", "$") if is_rev else ("Units", "")
act = actual if is_rev else actual_q
fcst = fc if is_rev else fc_q

st.title("Afficionado Coffee Roasters: Demand Forecast")

# KPIs
a = act[act["store_location"] == store]
f = fcst[fcst["store_location"] == store].head(horizon)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Forecast total", f"{pre}{f['forecast'].sum():,.0f}")
c2.metric("Average per day", f"{pre}{f['forecast'].mean():,.0f}")
c3.metric("Prediction interval", f"{pre}{f['lower'].sum():,.0f} to {pre}{f['upper'].sum():,.0f}")
c4.metric("Validated MAPE", f"{kpis[store]['validated_mape']}%" if is_rev else "Revenue only")

tabs = st.tabs(["Sales Forecast", "Hourly Demand", "Model Comparison",
                "Scenarios", "Category Demand", "Data Notes"])

# Sales Forecast
with tabs[0]:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=a["date"], y=a["revenue"], name="Actual"))
    fig.add_trace(go.Scatter(x=f["date"], y=f["upper"], line=dict(width=0), showlegend=False))
    fig.add_trace(go.Scatter(x=f["date"], y=f["lower"], fill="tonexty",
                             fillcolor="rgba(255,165,0,0.25)", line=dict(width=0), name="80% interval"))
    fig.add_trace(go.Scatter(x=f["date"], y=f["forecast"], name="Forecast", line=dict(color="orange")))
    fig.update_layout(title=f"{store}: daily forecast", yaxis_title=unit, height=450)
    st.plotly_chart(fig, use_container_width=True)

# Hourly Demand
with tabs[1]:
    if not is_rev:
        st.info("Hourly demand is available for revenue only. Switch the metric to Revenue ($).")
    else:
        hr = pd.read_csv("forecast_hourly.csv", parse_dates=["date"])
        hr = hr[hr["store_location"] == store]
        hr = hr[hr["date"] < hr["date"].min() + pd.Timedelta(days=horizon)]

        pivot = hr.pivot_table(index="hour", columns="date", values="hourly_forecast")
        heat = go.Figure(go.Heatmap(z=pivot.values, x=pivot.columns, y=pivot.index,
                                    colorscale="Oranges", colorbar=dict(title="$")))
        heat.update_layout(title=f"{store}: forecast hourly revenue", yaxis_title="Hour of day", height=450)
        st.plotly_chart(heat, use_container_width=True)

        avg = hr.groupby("hour")["hourly_forecast"].mean()
        st.metric("Peak hour", f"{int(avg.idxmax())}:00", f"about ${avg.max():,.0f} per hour")

        bar2 = go.Figure(go.Bar(x=avg.index, y=avg.values))
        bar2.update_layout(title=f"{store}: average forecast revenue by hour",
                           xaxis_title="Hour of day", yaxis_title="Revenue ($)", height=350)
        st.plotly_chart(bar2, use_container_width=True)

# Model Comparison
with tabs[2]:
    if not is_rev:
        st.info("Model comparison is available for revenue only. Switch the metric to Revenue ($).")
    else:
        res = pd.read_csv("model_results.csv")
        allm = pd.read_csv("forecast_all_models.csv", parse_dates=["date"])

        r = res[res["Store"] == store].set_index("Model").drop(columns="Store")
        st.subheader("Model errors on the June test (lower is better)")
        st.dataframe(r)

        bar = go.Figure(go.Bar(x=r.index, y=r["MAPE %"]))
        bar.update_layout(title=f"{store}: MAPE % by model", yaxis_title="MAPE %", height=350)
        st.plotly_chart(bar, use_container_width=True)

        chosen = st.multiselect("Compare model forecasts", sorted(allm["model"].unique()),
                                default=["Holt", "Prophet"])
        fig2 = go.Figure()
        for m in chosen:
            g = allm[(allm["store_location"] == store) & (allm["model"] == m)].head(horizon)
            fig2.add_trace(go.Scatter(x=g["date"], y=g["forecast"], name=m))
        fig2.update_layout(title=f"{store}: model forecasts", yaxis_title="Revenue ($)", height=400)
        st.plotly_chart(fig2, use_container_width=True)

# Scenarios
with tabs[3]:
    st.subheader("Best, expected and worst case")
    s1, s2, s3 = st.columns(3)
    s1.metric("Worst case", f"{pre}{f['lower'].sum():,.0f}")
    s2.metric("Expected", f"{pre}{f['forecast'].sum():,.0f}")
    s3.metric("Best case", f"{pre}{f['upper'].sum():,.0f}")

    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(x=f["date"], y=f["upper"], name="Best case", line=dict(color="green")))
    fig3.add_trace(go.Scatter(x=f["date"], y=f["forecast"], name="Expected", line=dict(color="orange")))
    fig3.add_trace(go.Scatter(x=f["date"], y=f["lower"], name="Worst case", line=dict(color="red")))
    fig3.update_layout(title=f"{store}: demand scenarios", yaxis_title=unit, height=400)
    st.plotly_chart(fig3, use_container_width=True)
    st.caption("Best and worst cases are the edges of the model's 80% prediction interval.")

# Category Demand
with tabs[4]:
    if not is_rev:
        st.info("Category demand is available for revenue only. Switch the metric to Revenue ($).")
    else:
        cat = pd.read_csv("forecast_category.csv", parse_dates=["date"])
        cat = cat[cat["store_location"] == store]

        choice = st.selectbox("Category", sorted(cat["category"].unique()))
        g = cat[cat["category"] == choice].head(horizon)

        k1, k2 = st.columns(2)
        k1.metric(f"{choice} forecast total", f"${g['forecast'].sum():,.0f}")
        k2.metric(f"{choice} average per day", f"${g['forecast'].mean():,.0f}")

        fig4 = go.Figure(go.Scatter(x=g["date"], y=g["forecast"], name=choice, line=dict(color="orange")))
        fig4.update_layout(title=f"{store}: {choice} daily forecast", yaxis_title="Revenue ($)", height=350)
        st.plotly_chart(fig4, use_container_width=True)

        totals = cat.groupby("category").apply(
            lambda x: x.sort_values("date").head(horizon)["forecast"].sum()).reset_index(name="forecast")
        fig5 = go.Figure(go.Bar(x=totals["category"], y=totals["forecast"]))
        fig5.update_layout(title=f"{store}: forecast revenue by category", yaxis_title="Revenue ($)", height=350)
        st.plotly_chart(fig5, use_container_width=True)

# Data Notes
with tabs[5]:
    st.subheader("Data notes and assumptions")
    st.markdown("""
- **Dataset:** 149,116 transactions from 3 stores (Astoria, Hell's Kitchen, Lower Manhattan), with no missing values or duplicate rows.
- **Dates:** the raw file has no date column. Dates were rebuilt from transaction order (the clock resets each new day), giving 181 days from 1 Jan to 30 Jun 2025. This is an assumption.
- **Missing transactions:** transaction IDs run to 149,456 but the file has 149,116 rows, so about 340 are missing.
- **Models:** Holt for Astoria and Lower Manhattan, Prophet for Hell's Kitchen, chosen by lowest error across 3 rolling 30-day windows.
- **Prediction intervals:** 80% intervals. Best and worst cases are the edges of this interval.
- **Hourly forecast:** June's hourly share of revenue applied to the daily forecast, so it assumes June's pattern continues.
- **Category forecasts:** made separately, so they do not add up exactly to store totals.
- **Quantity forecast:** uses the same models as revenue, but validation, hourly, model comparison and category views are revenue only.
- **Limits:** only 6 months of data, so yearly seasonality is not captured. The forecast assumes the upward trend continues.
    """)