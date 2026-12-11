"""Fetch World Bank price-level data and save it to data/raw."""

from pathlib import Path
from country_intelligence_platform.ingestion.world_bank import (
    fetch_price_levels,
)


def main():
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"

    raw_dir.mkdir(parents=True, exist_ok=True)

    price_levels = fetch_price_levels(
        start_year=2015,
        end_year=2025,
    )

    output_file = raw_dir / "world_bank_price_levels.csv"
    price_levels.to_csv(output_file, index=False)

    print(f"Fetched {len(price_levels)} observations")
    print(f"Countries represented: {price_levels['country_code'].nunique()}")
    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    main()
