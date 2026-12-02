"""Load the raw NBA CSVs from data/ into the `raw` schema of the `luka` Postgres database.

Tables are loaded as-is (no cleaning), so the database mirrors the source files.
The only change is lowercasing column names, so SQL doesn't need quoted identifiers.
Rerunning the script replaces the tables.

Usage (from the repo root, with the `luka` conda env active):
    python scripts/load_raw.py
"""
import getpass
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "csv"
DB_URL = f"postgresql+psycopg2://{getpass.getuser()}@localhost:5432/luka"
SCHEMA = "raw"


def main():
    csv_files = sorted(DATA_DIR.glob("*.csv"))
    if not csv_files:
        raise SystemExit(f"No CSV files found in {DATA_DIR}")

    engine = create_engine(DB_URL)
    with engine.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}"))

    print(f"{'table':<22}{'csv rows':>12}{'db rows':>12}")
    for path in csv_files:
        table = path.stem
        df = pd.read_csv(path, low_memory=False)
        df.columns = df.columns.str.lower()

        df.to_sql(
            table,
            engine,
            schema=SCHEMA,
            if_exists="replace",
            index=False,
            chunksize=1_000,
            method="multi",
        )

        # Validate the load: rows in the database should match rows read from the CSV.
        with engine.connect() as conn:
            db_rows = conn.execute(text(f"SELECT COUNT(*) FROM {SCHEMA}.{table}")).scalar()
        status = "OK" if db_rows == len(df) else "MISMATCH"
        print(f"{table:<22}{len(df):>12,}{db_rows:>12,}  {status}")


if __name__ == "__main__":
    main()
