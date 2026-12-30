from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"
SQL_DIR = ROOT / "sql"
SEED = 42


def make_dirs():
    for d in (RAW, PROCESSED, MODELS, REPORTS):
        d.mkdir(parents=True, exist_ok=True)
