"""Script that runs ingestion/rest_countries and saves the data to data/raw"""
from pathlib import Path

from country_intelligence_platform.ingestion.rest_countries import fetch_countries


def main():
    project_root = Path(__file__).resolve().parents[1]
    output_dir = project_root / "data" / "raw"
    output_dir.mkdir(parents=True, exist_ok=True)

    df = fetch_countries()

    output_file = output_dir / "countries.csv"
    df.to_csv(output_file, index=False)

    print(f"Retrieved {len(df)} countries.")
    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    main()
