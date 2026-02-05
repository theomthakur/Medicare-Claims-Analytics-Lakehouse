from pathlib import Path

import duckdb
import pandas as pd


def read_parquet_df(path: Path) -> pd.DataFrame:
    con = duckdb.connect()
    return con.execute("SELECT * FROM read_parquet(?)", [str(path)]).df()


def write_parquet_df(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.register("df", df)
    # DuckDB does not support parameter binding for COPY targets.
    safe_path = str(path).replace("'", "''")
    con.execute(f"COPY df TO '{safe_path}' (FORMAT PARQUET)")
