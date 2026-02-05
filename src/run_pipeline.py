from pathlib import Path

from bronze_ingest import ingest_claims, ingest_providers
from download_claims import download_claims
from download_providers import download_providers
from gold_metrics import build_gold
from quality_checks import run_quality_checks
from silver_transform import build_silver


def main() -> None:
    claims_raw = download_claims(overwrite=False)
    claims_bronze = ingest_claims(claims_raw)

    providers_raw = download_providers(claims_bronze, overwrite=False)
    providers_bronze = ingest_providers(providers_raw)

    silver_path = build_silver(claims_bronze, providers_bronze)
    run_quality_checks(silver_path)
    build_gold(silver_path)

    print("Pipeline complete.")


if __name__ == "__main__":
    main()
