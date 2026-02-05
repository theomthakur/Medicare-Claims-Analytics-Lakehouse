from pathlib import Path

import duckdb
import pandas as pd

from config import GOLD_DIR
from parquet_io import write_parquet_df


def build_gold(silver_path: Path) -> tuple[Path, Path]:
    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    output_parquet = GOLD_DIR / "metrics.parquet"
    output_csv = GOLD_DIR / "metrics.csv"

    con = duckdb.connect()
    safe_path = str(silver_path).replace("'", "''")
    con.execute(f"CREATE VIEW claims AS SELECT * FROM read_parquet('{safe_path}')")

    metrics = con.execute(
        """
        SELECT
            provider_state,
            provider_type,
            data_year,
            SUM(tot_mdcr_pymt_amt) AS total_payments,
            SUM(tot_benes) AS total_beneficiaries,
            SUM(tot_srvcs) AS total_services,
            CASE
                WHEN SUM(tot_benes) > 0 THEN SUM(tot_mdcr_pymt_amt) / SUM(tot_benes)
                ELSE NULL
            END AS payment_per_beneficiary,
            CASE
                WHEN SUM(tot_benes) > 0 THEN SUM(bene_dual_cnt) / SUM(tot_benes)
                ELSE NULL
            END AS dual_share
        FROM claims
        GROUP BY provider_state, provider_type, data_year
        """
    ).df()

    write_parquet_df(metrics, output_parquet)
    metrics.to_csv(output_csv, index=False)

    return output_parquet, output_csv


if __name__ == "__main__":
    build_gold(Path("data/silver/claims_enriched.parquet"))
