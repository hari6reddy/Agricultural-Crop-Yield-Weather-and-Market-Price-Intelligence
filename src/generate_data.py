"""Create reproducible SYNTHETIC data (not real measurements), with some dirty rows."""
import numpy as np
import pandas as pd

from config import RAW, SEED

DISTRICTS = ["Mysuru", "Mandya", "Tumakuru", "Belagavi", "Dharwad", "Raichur"]
SOILS = ["Loamy", "Clay", "Sandy", "Black", "Red"]
# crop: (base yield t/ha, ideal rain mm, ideal temp C, base price Rs/quintal)
CROPS = {"Rice": (3.8, 1100, 27, 2200), "Maize": (3.2, 700, 25, 1900),
         "Ragi": (2.0, 600, 26, 3000), "Cotton": (1.8, 750, 29, 6500)}


def generate():
    rng = np.random.default_rng(SEED)
    farms, prices = [], []
    for year in range(2015, 2025):
        for district in DISTRICTS:
            for crop, (base, rain0, temp0, _) in CROPS.items():
                for _ in range(8):
                    rain = max(150, rng.normal(rain0, 180))
                    temp = rng.normal(temp0, 2)
                    ph = rng.normal(6.7, 0.6)
                    nitrogen = rng.uniform(40, 140)
                    soil = rng.choice(SOILS)
                    factor = (1 - ((rain - rain0) / rain0) ** 2 * 0.8
                              - ((temp - temp0) / 12) ** 2 - abs(ph - 6.7) * 0.08
                              + (nitrogen - 90) * 0.002 + (0.08 if soil in ("Loamy", "Black") else 0))
                    farms.append([year, district, crop, soil, rain, temp, ph, nitrogen,
                                  max(0.2, base * factor + rng.normal(0, 0.15))])
    for crop, (_, _, _, base_price) in CROPS.items():
        for district in DISTRICTS:
            level = base_price * rng.uniform(0.93, 1.07)
            noise = 0.0
            for i, date in enumerate(pd.date_range("2015-01-01", "2024-12-01", freq="MS")):
                noise = 0.6 * noise + rng.normal(0, 0.035)
                season = 0.08 * np.sin(2 * np.pi * (date.month - 3) / 12)
                prices.append([date.strftime("%Y-%m-%d"), district, crop,
                               level * (1 + 0.004 * i) * (1 + season + noise),
                               rng.uniform(100, 900)])
    farms = pd.DataFrame(farms, columns=["year", "district", "crop", "soil_type", "rainfall_mm",
                                         "temperature_c", "soil_ph", "nitrogen_kg_ha", "yield_t_ha"])
    prices = pd.DataFrame(prices, columns=["date", "district", "crop", "modal_price", "arrivals_tonnes"])
    # deliberately inject problems for the cleaning step
    for col in ("rainfall_mm", "soil_ph"):
        farms.loc[rng.choice(len(farms), 40, replace=False), col] = np.nan
    farms.loc[rng.choice(len(farms), 25, replace=False), "crop"] = " rice "
    farms = pd.concat([farms, farms.sample(30, random_state=SEED)], ignore_index=True)
    farms.to_csv(RAW / "farm_records.csv", index=False)
    prices.to_csv(RAW / "market_prices.csv", index=False)
