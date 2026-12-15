
"""Download The Economist's Big Mac Index and save it to data/raw."""

from pathlib import Path
from country_intelligence_platform.ingestion.big_mac import fetch_big_mac_index


def main():
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    big_mac_data = fetch_big_mac_index()
    output_file = raw_dir / "big_mac_index.csv"
    big_mac_data.to_csv(output_file, index=False)

    print(f"Fetched {len(big_mac_data)} observations")
    print(f"Countries/areas represented: {big_mac_data['iso_a3'].nunique()}")
    print(
        f"Date range: {big_mac_data['date'].min().date()} "
        f"to {big_mac_data['date'].max().date()}"
    )
    print(f"Saved to: {output_file}")

if __name__ == "__main__":
    main()
