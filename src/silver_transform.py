from pathlib import Path

import pandas as pd

from config import SILVER_DIR
from parquet_io import read_parquet_df, write_parquet_df


def build_silver(claims_path: Path, providers_path: Path) -> Path:
    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    output_path = SILVER_DIR / "claims_enriched.parquet"

    claims = read_parquet_df(claims_path)
    providers = read_parquet_df(providers_path)

    claims["npi"] = claims["npi"].astype(str).str.zfill(10)
    providers["npi"] = providers["npi"].astype(str).str.zfill(10)

    claims = claims.dropna(subset=["npi", "provider_type", "provider_state"])

    for col in ["tot_mdcr_pymt_amt", "tot_benes", "tot_srvcs"]:
        if col in claims.columns:
            claims = claims[claims[col] >= 0]

    enriched = claims.merge(providers, on="npi", how="left")
    write_parquet_df(enriched, output_path)

    return output_path


if __name__ == "__main__":
    build_silver(Path("data/bronze/claims.parquet"), Path("data/bronze/providers.parquet"))
