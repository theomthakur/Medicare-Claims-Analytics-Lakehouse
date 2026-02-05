import json
from pathlib import Path
from typing import Iterable

import pandas as pd

from config import BRONZE_DIR, DATA_YEAR, RAW_DIR
from parquet_io import write_parquet_df


def _read_jsonl(path: Path) -> Iterable[dict]:
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def _to_snake_case(name: str) -> str:
    return (
        name.replace(" ", "_")
        .replace("-", "_")
        .replace("/", "_")
        .replace("__", "_")
        .lower()
    )


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [_to_snake_case(col) for col in df.columns]
    return df


def _coerce_numeric(df: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    for col in columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def ingest_claims(raw_path: Path) -> Path:
    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    output_path = BRONZE_DIR / "claims.parquet"

    records = list(_read_jsonl(raw_path))
    df = pd.DataFrame(records)
    df = _normalize_columns(df)

    keep_cols = [
        "rndrng_npi",
        "rndrng_prvdr_type",
        "rndrng_prvdr_state_abrvtn",
        "tot_benes",
        "tot_srvcs",
        "tot_sbmtd_chrg",
        "tot_mdcr_alowd_amt",
        "tot_mdcr_pymt_amt",
        "tot_mdcr_stdzd_amt",
        "bene_avg_age",
        "bene_feml_cnt",
        "bene_male_cnt",
        "bene_race_wht_cnt",
        "bene_race_black_cnt",
        "bene_race_hspnc_cnt",
        "bene_dual_cnt",
        "bene_ndual_cnt",
    ]
    df = df[[col for col in keep_cols if col in df.columns]]

    numeric_cols = [
        "tot_benes",
        "tot_srvcs",
        "tot_sbmtd_chrg",
        "tot_mdcr_alowd_amt",
        "tot_mdcr_pymt_amt",
        "tot_mdcr_stdzd_amt",
        "bene_avg_age",
        "bene_feml_cnt",
        "bene_male_cnt",
        "bene_race_wht_cnt",
        "bene_race_black_cnt",
        "bene_race_hspnc_cnt",
        "bene_dual_cnt",
        "bene_ndual_cnt",
    ]
    df = _coerce_numeric(df, numeric_cols)

    df = df.rename(
        columns={
            "rndrng_npi": "npi",
            "rndrng_prvdr_type": "provider_type",
            "rndrng_prvdr_state_abrvtn": "provider_state",
        }
    )
    df["data_year"] = DATA_YEAR

    write_parquet_df(df, output_path)
    return output_path


def ingest_providers(raw_path: Path) -> Path:
    BRONZE_DIR.mkdir(parents=True, exist_ok=True)
    output_path = BRONZE_DIR / "providers.parquet"

    records = list(_read_jsonl(raw_path))
    df = pd.json_normalize(records)
    df = _normalize_columns(df)

    keep_cols = [
        "number",
        "basic.first_name",
        "basic.last_name",
        "basic.organization_name",
        "basic.entity_type",
        "primary_taxonomies",
        "addresses",
    ]
    df = df[[col for col in keep_cols if col in df.columns]]

    df = df.rename(
        columns={
            "number": "npi",
            "basic.first_name": "first_name",
            "basic.last_name": "last_name",
            "basic.organization_name": "organization_name",
            "basic.entity_type": "entity_type",
        }
    )

    def _extract_primary_taxonomy(taxonomies):
        if isinstance(taxonomies, list) and taxonomies:
            return taxonomies[0].get("desc")
        return None

    def _extract_primary_address(addresses, field):
        if isinstance(addresses, list) and addresses:
            return addresses[0].get(field)
        return None

    if "primary_taxonomies" in df.columns:
        df["primary_taxonomy"] = df["primary_taxonomies"].apply(_extract_primary_taxonomy)
    else:
        df["primary_taxonomy"] = None

    if "addresses" in df.columns:
        df["city"] = df["addresses"].apply(lambda x: _extract_primary_address(x, "city"))
        df["state"] = df["addresses"].apply(lambda x: _extract_primary_address(x, "state"))
    else:
        df["city"] = None
        df["state"] = None

    df = df.drop(columns=["primary_taxonomies", "addresses"], errors="ignore")
    write_parquet_df(df, output_path)

    return output_path


def run_bronze_ingest() -> tuple[Path, Path]:
    claims_raw = RAW_DIR / "cms_claims_2023.jsonl"
    providers_raw = RAW_DIR / "nppes_providers.jsonl"

    claims_path = ingest_claims(claims_raw)
    providers_path = ingest_providers(providers_raw)

    return claims_path, providers_path


if __name__ == "__main__":
    run_bronze_ingest()
