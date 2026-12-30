"""Browser dashboard: streamlit run app.py"""
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed"

st.set_page_config(page_title="Crop Yield & Price Intelligence", page_icon="🌾", layout="wide")
st.title("Crop Yield, Weather & Market Price Intelligence")
st.caption("Built on synthetic sample data, so results are for demonstration only.")

if not (ROOT / "models" / "price_model.joblib").exists():
    st.error("Run `python main.py` first, then refresh this page.")
    st.stop()

farms = pd.read_csv(DATA / "farm_clean.csv")
prices = pd.read_csv(DATA / "price_features.csv", parse_dates=["date"])
crop = st.sidebar.selectbox("Crop", sorted(farms["crop"].unique()))
district = st.sidebar.selectbox("District", sorted(farms["district"].unique()))
f = farms[(farms.crop == crop) & (farms.district == district)]
p = prices[(prices.crop == crop) & (prices.district == district)]

how, yields, market, predict = st.tabs(["How it works", "Yield", "Market price", "Predict yield"])

with how:
    st.markdown("""
1. **Data**: farm records (weather, soil, yield) and monthly market prices
2. **Cleaning**: remove duplicates, fix crop names, build price features
3. **SQL analysis**: summaries using SQLite
4. **Machine learning**: compare three models, test on 2023-2024
5. **Dashboard**: this page
""")
    st.subheader("Model results (lower error is better)")
    st.dataframe(pd.read_csv(ROOT / "reports" / "model_metrics.csv"), hide_index=True)

with yields:
    st.metric("Average yield (t/ha)", f"{f.yield_t_ha.mean():.2f}")
    st.line_chart(f.groupby(f.year.astype(str))["yield_t_ha"].mean())
    st.scatter_chart(f, x="rainfall_mm", y="yield_t_ha")

with market:
    st.metric("Latest price (Rs/quintal)", f"{p.modal_price.iloc[-1]:,.0f}")
    st.line_chart(p.set_index("date")["modal_price"])
    st.subheader("Test period: actual vs predicted")
    pred = pd.read_csv(DATA / "price_predictions.csv", parse_dates=["date"])
    pred = pred[(pred.crop == crop) & (pred.district == district)]
    st.line_chart(pred.set_index("date")[["modal_price", "predicted"]])

with predict:
    st.write(f"Estimate yield for **{crop}** in **{district}**")
    row = {"crop": crop, "district": district,
           "soil_type": st.selectbox("Soil type", sorted(farms.soil_type.unique()))}
    for col, label in (("rainfall_mm", "Rainfall (mm)"), ("temperature_c", "Temperature (°C)"),
                       ("soil_ph", "Soil pH"), ("nitrogen_kg_ha", "Nitrogen (kg/ha)")):
        low, high = farms[farms.crop == crop][col].quantile([0.01, 0.99])
        row[col] = st.slider(label, float(low), float(high), float((low + high) / 2))
    saved = joblib.load(ROOT / "models" / "yield_model.joblib")
    result = saved["model"].predict(pd.DataFrame([row])[saved["features"]])[0]
    st.metric("Predicted yield (t/ha)", f"{result:.2f}")