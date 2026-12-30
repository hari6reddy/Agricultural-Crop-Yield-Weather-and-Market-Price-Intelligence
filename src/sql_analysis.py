"""Load clean data into SQLite and run the queries in sql/analysis.sql."""
import sqlite3

import pandas as pd

from config import PROCESSED, SQL_DIR


def run_sql(farms, prices):
    con = sqlite3.connect(PROCESSED / "agri.db")
    try:
        farms.to_sql("farms", con, if_exists="replace", index=False)
        prices.to_sql("prices", con, if_exists="replace", index=False)
        for block in (SQL_DIR / "analysis.sql").read_text().split("-- name:")[1:]:
            name, query = block.split("\n", 1)
            pd.read_sql(query, con).to_csv(PROCESSED / f"{name.strip()}.csv", index=False)
        con.commit()
    finally:
        con.close()
