# Power BI dashboard guide

Run `python main.py`, then in Power BI Desktop use **Get data > Text/CSV** and load from `data/processed/`:
`farm_clean.csv`, `price_features.csv`, `yield_predictions.csv`, `price_predictions.csv`.

## Measures
    Avg Yield = AVERAGE(farm_clean[yield_t_ha])
    Avg Price = AVERAGE(price_features[modal_price])
    Total Arrivals = SUM(price_features[arrivals_tonnes])
    Price MAE = AVERAGEX(price_predictions, ABS(price_predictions[modal_price] - price_predictions[predicted]))

## Pages
1. **Yield**: card (Avg Yield), line chart by year and crop, bar chart by district, slicers for crop and soil type.
2. **Market**: card (Avg Price), line chart by date and crop, column chart of Total Arrivals.
3. **Predictions**: line chart of actual vs predicted price by date, card (Price MAE).
