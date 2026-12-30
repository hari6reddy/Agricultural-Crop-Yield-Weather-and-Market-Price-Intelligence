"""Train on earlier years, test on the latest two, and compare with simple baselines."""
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from config import MODELS, PROCESSED, REPORTS, SEED

TEST_FROM, VALID_FROM = 2023, 2021

TASKS = {
    "yield": ("yield_t_ha", ["crop", "district", "soil_type"],
              ["rainfall_mm", "temperature_c", "soil_ph", "nitrogen_kg_ha"]),
    "price": ("modal_price", ["crop", "district"],
              ["year", "month_sin", "month_cos", "price_lag_1", "price_lag_12", "price_avg_3"]),
}


def candidates():
    return {"Ridge": Ridge(),
            "RandomForest": RandomForestRegressor(n_estimators=150, min_samples_leaf=3, random_state=SEED),
            "GradientBoosting": HistGradientBoostingRegressor(random_state=SEED)}


def build(estimator, cats, nums):
    prep = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cats),
                              ("num", SimpleImputer(strategy="median"), nums)])
    return make_pipeline(prep, estimator)


def train(task, df):
    target, cats, nums = TASKS[task]
    cols = cats + nums
    fit, valid = df[df.year < VALID_FROM], df[df.year.between(VALID_FROM, TEST_FROM - 1)]
    past, test = df[df.year < TEST_FROM], df[df.year >= TEST_FROM]

    # choose the model on validation years; the test years stay untouched
    scores = {name: mean_absolute_error(valid[target], build(m, cats, nums).fit(fit[cols], fit[target]).predict(valid[cols]))
              for name, m in candidates().items()}
    best = min(scores, key=scores.get)
    model = build(candidates()[best], cats, nums).fit(past[cols], past[target])
    pred = model.predict(test[cols])

    if task == "price":
        baseline = test["price_lag_1"]  # "same as last month"
    else:
        means = past.groupby("crop")[target].mean()  # "crop average"
        baseline = test["crop"].map(means)

    joblib.dump({"model": model, "features": cols}, MODELS / f"{task}_model.joblib")
    out = test.copy()
    out["predicted"] = pred
    out.to_csv(PROCESSED / f"{task}_predictions.csv", index=False)
    return {"task": task, "model": best, "test_mae": round(mean_absolute_error(test[target], pred), 3),
            "baseline_mae": round(mean_absolute_error(test[target], baseline), 3),
            "test_r2": round(r2_score(test[target], pred), 3)}


def train_all(farms, prices):
    metrics = pd.DataFrame([train("yield", farms), train("price", prices)])
    metrics.to_csv(REPORTS / "model_metrics.csv", index=False)
    return metrics
