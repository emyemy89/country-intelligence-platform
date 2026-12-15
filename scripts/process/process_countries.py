"""Process raw country metadata and save the cleaned dataset."""

from pathlib import Path
import pandas as pd
from country_intelligence_platform.processing.countries import process_countries


def main():
    project_root = Path(__file__).resolve().parents[2]
    input_file = project_root / "data" / "raw" / "countries.csv"
    output_file = project_root / "data" / "processed" / "countries_processed.csv"
    countries = pd.read_csv(input_file)
    processed = process_countries(countries)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    processed.to_csv(output_file, index=False)

    print(f"Processed {len(processed)} countries.")
    print(f"Saved to: {output_file}")

if __name__ == "__main__":
    main()
