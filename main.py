"""Run the whole project: python main.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from charts import make_charts
from clean import clean_farms, clean_prices
from config import RAW, make_dirs
from generate_data import generate
from models import train_all
from sql_analysis import run_sql


def main():
    make_dirs()
    if not (RAW / "farm_records.csv").exists() or not (RAW / "market_prices.csv").exists():
        print("1/5 Generating sample data...")
        generate()
    print("2/5 Cleaning data...")
    farms, prices = clean_farms(), clean_prices()
    print("3/5 Running SQL analysis...")
    run_sql(farms, prices)
    print("4/5 Training models...")
    metrics = train_all(farms, prices)
    print("5/5 Creating charts...")
    make_charts(farms, prices)
    print("\n" + metrics.to_string(index=False))
    print("\nDone. See data/processed, models and reports.")


if __name__ == "__main__":
    main()
