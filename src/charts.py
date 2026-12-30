import matplotlib

matplotlib.use("Agg")  # save files without opening windows
import matplotlib.pyplot as plt
import pandas as pd

from config import PROCESSED, REPORTS


def _save(name, title, ylabel):
    plt.title(title)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(REPORTS / name, dpi=130)
    plt.close()


def make_charts(farms, prices):
    for df, value, name, title, unit in (
            (farms, "yield_t_ha", "yield_trend.png", "Average yield by year", "t/ha"),
            (prices, "modal_price", "price_trend.png", "Average market price by year", "Rs/quintal")):
        df.pivot_table(index="year", columns="crop", values=value).plot(figsize=(9, 5), marker="o")
        _save(name, title, unit)
    farms.plot.scatter(x="rainfall_mm", y="yield_t_ha", alpha=0.3, figsize=(9, 5))
    _save("rainfall_vs_yield.png", "Rainfall vs yield (all crops)", "t/ha")
    pred = pd.read_csv(PROCESSED / "price_predictions.csv", parse_dates=["date"])
    pred.groupby("date")[["modal_price", "predicted"]].mean().plot(figsize=(9, 5))
    _save("price_actual_vs_predicted.png", "Test period: actual vs predicted price", "Rs/quintal")
