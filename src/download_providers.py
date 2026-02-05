import json
from pathlib import Path
from typing import Iterable, List

import pandas as pd
import requests
from tqdm import tqdm

from config import NPPES_API_BASE, NPPES_MAX_PROVIDERS, RAW_DIR
from parquet_io import read_parquet_df


def _write_jsonl(path: Path, records: Iterable[dict]) -> None:
    with path.open("a", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record))
            handle.write("\n")


def download_providers(claims_parquet: Path, overwrite: bool = False) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    output_path = RAW_DIR / "nppes_providers.jsonl"

    if output_path.exists() and not overwrite:
        return output_path

    if output_path.exists():
        output_path.unlink()

    claims_df = read_parquet_df(claims_parquet)
    npi_list = (
        claims_df["npi"].dropna().astype(str).str.zfill(10).drop_duplicates().head(NPPES_MAX_PROVIDERS)
    )

    with tqdm(total=len(npi_list), desc="Downloading NPPES providers", unit="npi") as bar:
        for npi in npi_list:
            params = {"number": npi, "version": "2.1"}
            response = requests.get(NPPES_API_BASE, params=params, timeout=60)
            response.raise_for_status()
            payload = response.json()
            if payload.get("results"):
                _write_jsonl(output_path, payload["results"])
            bar.update(1)

    return output_path


if __name__ == "__main__":
    from pathlib import Path as _Path
    download_providers(_Path("data/bronze/claims.parquet"), overwrite=False)
