"""Fetch travel advisories and save them to data/raw."""

from pathlib import Path
from country_intelligence_platform.ingestion.travel_advisories import fetch_travel_advisories


def main():
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    advisories = fetch_travel_advisories()
    output_file = raw_dir / "travel_advisories.csv"
    advisories.to_csv(output_file, index=False)

    print(f"Fetched {len(advisories)} advisory records")
    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    main()