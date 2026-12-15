
import json
import time
from pathlib import Path

import httpx
import pandas as pd

from country_intelligence_platform.ingestion.wikivoyage import fetch_article
from country_intelligence_platform.processing.documents import (
    extract_sections,
    chunk_sections,
    validate_chunks,
)


def save_jsonl(records, output_file):
    with output_file.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_valid_checkpoint(checkpoint: Path, country_code: str):
    """Load and validate a country's existing processed checkpoint."""
    try:
        records = []
        with checkpoint.open("r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    records.append(json.loads(line))
        if not records:
            return None
        required_fields = {"country_code", "chunk_index", "section_title", "text",}

        for record in records:
            if not required_fields.issubset(record):
                return None
            if record["country_code"] != country_code:
                return None
            if not isinstance(record["text"], str) or not record["text"].strip():
                return None
            # Add IDs to older records that do not have them.
            record["chunk_id"] = (
                f"{country_code}_{int(record['chunk_index']):04d}"
            )
        # Ensure chunk IDs are unique.
        chunk_ids = [record["chunk_id"] for record in records]
        if len(chunk_ids) != len(set(chunk_ids)):
            return None
        # Validate token lengths using the existing tokenizer.
        chunks = [
            {
                "section_title": record["section_title"],
                "text": record["text"],
            }
            for record in records
        ]
        validate_chunks(chunks)
        # Save the migrated records, including their new IDs.
        save_jsonl(records, checkpoint)
        return records

    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
        return None



def main():
    project_root = Path(__file__).resolve().parents[2]

    countries_file = (
        project_root / "data" / "processed" / "countries_processed.csv"
    )
    raw_dir = project_root / "data" / "raw" / "wikivoyage"
    processed_dir = (
        project_root / "data" / "processed" / "wikivoyage"
    )
    country_chunks_dir = processed_dir / "countries"

    raw_dir.mkdir(parents=True, exist_ok=True)
    country_chunks_dir.mkdir(parents=True, exist_ok=True)

    output_file = processed_dir / "wikivoyage_chunks.jsonl"
    failed_file = processed_dir / "wikivoyage_failures.json"

    countries = pd.read_csv(countries_file)

    # Migrate records from the previous combined JSONL file.
    # This preserves previously processed countries.
    if output_file.exists():
        existing_records = {}

        with output_file.open("r", encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue

                record = json.loads(line)
                code = record["country_code"]
                existing_records.setdefault(code, []).append(record)

        for code, records in existing_records.items():
            checkpoint = country_chunks_dir / f"{code}.jsonl"

            if not checkpoint.exists():
                save_jsonl(records, checkpoint)

    failed_countries = []

    for _, country in countries.iterrows():
        country_code = country["country_code"]
        country_name = country["name"]

        checkpoint = country_chunks_dir / f"{country_code}.jsonl"
        raw_file = raw_dir / f"{country_code}.json"

        # Skip countries already processed if the existing checkpoint is valid.
        if checkpoint.exists():
            existing_records = load_valid_checkpoint(checkpoint, country_code,)
            if existing_records is not None:
                print(
                    f"Skipping {country_name} ({country_code}): "
                    f"{len(existing_records)} valid chunks found."
                )
                continue
            print("  Existing checkpoint is invalid. Reprocessing from raw data.")

        print(f"Processing {country_name} ({country_code})...")

        try:
            # Reuse previously downloaded HTML when available.
            if raw_file.exists():
                print("  Using existing raw article.")

                with raw_file.open("r", encoding="utf-8") as file:
                    article = json.load(file)


            else:
                print("  Downloading article...")
                while True:
                    try:
                        article = fetch_article(country_name)
                        break
                    except httpx.HTTPStatusError as error:
                        if error.response.status_code != 429:
                            raise
                        print("  API rate limit reached. Waiting 5 minutes...")
                        time.sleep(300)
                        print("  Retrying the same country...")

                with raw_file.open("w", encoding="utf-8") as file:

                    json.dump(article, file, ensure_ascii=False)

            # Extract and chunk article.
            sections = extract_sections(article["html"])
            chunks = chunk_sections(sections)
            validate_chunks(chunks)

            if not chunks:
                raise ValueError("Article produced no text chunks.")

            records = []

            for index, chunk in enumerate(chunks):
                records.append({
                    "doc_id": f"wikivoyage_{country_code}",
                    "country": country_name,
                    "country_code": country_code,
                    "article_title": article["title"],
                    "section_title": chunk["section_title"],
                    "chunk_index": index,
                    "text": chunk["text"],
                    "source_url": article["source_url"],
                    "revision_id": article["revision_id"],
                    "chunk_id": f"{country_code}_{index:04d}",
                })

            # Save immediately: this is the completion checkpoint.
            save_jsonl(records, checkpoint)

            print(f"  Retrieved and saved {len(records)} chunks.")

            failed_countries.append({
                "country_code": country_code,
                "country_name": country_name,
                "error": str(error),
            })
            print(f"  Failed: {error}")

        except Exception as error:
            failed_countries.append({
                "country_code": country_code,
                "country_name": country_name,
                "error": str(error),
            })
            print(f"  Failed: {error}")

        # Delay between API requests.
        time.sleep(2)

    # Rebuild the combined dataset from all country checkpoints.
    all_records = []

    for checkpoint in sorted(country_chunks_dir.glob("*.jsonl")):
        with checkpoint.open("r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    all_records.append(json.loads(line))

    save_jsonl(all_records, output_file)

    # Save failures for inspection.
    with failed_file.open("w", encoding="utf-8") as file:
        json.dump(failed_countries, file, indent=2, ensure_ascii=False)

    processed_codes = {
        path.stem for path in country_chunks_dir.glob("*.jsonl")
    }

    print("\nIngestion summary")
    print(f"Countries in source dataset: {len(countries)}")
    print(f"Countries processed: {len(processed_codes)}")
    print(f"Total chunks: {len(all_records)}")
    print(f"Failures in this run: {len(failed_countries)}")
    print(f"Combined dataset: {output_file}")


if __name__ == "__main__":
    main()
