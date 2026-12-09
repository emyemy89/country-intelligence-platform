
"""Process travel advisories and map them to ISO-3 country codes."""

from pathlib import Path
import pandas as pd

from country_intelligence_platform.processing.countries import process_advisories

def main():
    project_root = Path(__file__).resolve().parents[1]
    raw_dir = project_root / "data" / "raw"
    processed_dir = project_root / "data" / "processed"

    advisories = pd.read_csv(raw_dir / "travel_advisories.csv")
    countries = pd.read_csv(processed_dir / "countries_processed.csv")

    processed = process_advisories(advisories, countries)

    processed_dir.mkdir(parents=True, exist_ok=True)
    output_file = processed_dir / "advisories_processed.csv"
    processed.to_csv(output_file, index=False)

    unmatched = processed[processed["country_code"].isna()]

    print(f"Processed advisories: {len(processed)}")
    print(f"Matched records: {len(processed) - len(unmatched)}")
    print(f"Unmatched records: {len(unmatched)}")

    if not unmatched.empty:
        print("\nUnmatched country names:")
        print(unmatched["country_name"].drop_duplicates().to_list())

    print(f"\nSaved to: {output_file}")


if __name__ == "__main__":
    main()
