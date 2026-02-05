import json
import time
from pathlib import Path
from typing import Iterable, List

import requests
from tqdm import tqdm

from config import CMS_API_BASE, CMS_DATASET_VERSION_ID, CMS_MAX_ROWS, CMS_PAGE_SIZE, RAW_DIR


def _extract_records(payload) -> List[dict]:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("data", "results", "records"):
            if key in payload and isinstance(payload[key], list):
                return payload[key]
    return []


def _write_jsonl(path: Path, records: Iterable[dict]) -> None:
    with path.open("a", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record))
            handle.write("\n")


def _get_with_retries(url: str, params: dict, max_retries: int = 5) -> requests.Response:
    headers = {"Accept": "application/json", "User-Agent": "claims-lakehouse/1.0"}
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, params=params, headers=headers, timeout=60)
            response.raise_for_status()
            return response
        except requests.RequestException:
            if attempt == max_retries:
                raise
            time.sleep(2**attempt)


def download_claims(overwrite: bool = False) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    output_path = RAW_DIR / "cms_claims_2023.jsonl"

    if output_path.exists() and not overwrite:
        return output_path

    if output_path.exists():
        output_path.unlink()

    endpoint = f"{CMS_API_BASE}/{CMS_DATASET_VERSION_ID}/data"
    total_fetched = 0
    offset = 0

    with tqdm(total=CMS_MAX_ROWS, desc="Downloading CMS claims", unit="rows") as bar:
        while total_fetched < CMS_MAX_ROWS:
            params = {"size": CMS_PAGE_SIZE, "offset": offset}
            response = _get_with_retries(endpoint, params=params)
            try:
                payload = response.json()
            except requests.JSONDecodeError:
                if total_fetched == 0:
                    time.sleep(2)
                    continue
                break

            records = _extract_records(payload)

            if not records:
                break

            _write_jsonl(output_path, records)
            batch_count = len(records)
            total_fetched += batch_count
            offset += batch_count
            bar.update(batch_count)

            if batch_count < CMS_PAGE_SIZE:
                break

    return output_path


if __name__ == "__main__":
    download_claims(overwrite=False)
