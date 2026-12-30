"""Cleaning, validation and feature engineering."""
import numpy as np
import pandas as pd

from config import PROCESSED, RAW


def clean_farms():
    df = pd.read_csv(RAW / "farm_records.csv").drop_duplicates()
    df["crop"] = df["crop"].str.strip().str.title()
    df = df[df["yield_t_ha"] > 0]
    df = df[df["soil_ph"].isna() | df["soil_ph"].between(3.5, 10)].reset_index(drop=True)
    # Missing values are filled inside the model pipeline, so test data never leaks into training
    df.to_csv(PROCESSED / "farm_clean.csv", index=False)
    return df


def clean_prices():
    df = pd.read_csv(RAW / "market_prices.csv", parse_dates=["date"]).drop_duplicates()
    df = df[df["modal_price"] > 0].sort_values(["crop", "district", "date"])
    group = df.groupby(["crop", "district"])["modal_price"]
    # every price feature uses only PAST months
    df["price_lag_1"] = group.shift(1)
    df["price_lag_12"] = group.shift(12)
    df["price_avg_3"] = group.transform(lambda s: s.shift(1).rolling(3).mean())
    df["month_sin"] = np.sin(2 * np.pi * df["date"].dt.month / 12)
    df["month_cos"] = np.cos(2 * np.pi * df["date"].dt.month / 12)
    df["year"] = df["date"].dt.year
    df = df.dropna().reset_index(drop=True)
    df.to_csv(PROCESSED / "price_features.csv", index=False, date_format="%Y-%m-%d")
    return df
