from pathlib import Path
import pandas as pd
from country_intelligence_platform.processing.world_bank import process_price_levels


def main():
    project_root = Path(__file__).resolve().parents[2]
    raw_file = (project_root / "data" / "raw" / "world_bank_price_levels.csv")
    output_dir = project_root / "data" / "processed"
    output_file = output_dir / "world_bank_processed.csv"

    price_levels = pd.read_csv(raw_file)
    processed = process_price_levels(price_levels)
    output_dir.mkdir(parents=True, exist_ok=True)
    processed.to_csv(output_file, index=False)
    print(f"Processed records: {len(processed)}")
    print(f"Countries: {processed['country_code'].nunique()}")
    print(
        f"Year range: {processed['year'].min()}–"
        f"{processed['year'].max()}"
    )
    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    main()
