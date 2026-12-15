from pathlib import Path
import pandas as pd
from country_intelligence_platform.processing.big_mac import process_big_mac_index


def main():
    project_root = Path(__file__).resolve().parents[2]
    raw_file = project_root / "data" / "raw" / "big_mac_index.csv"
    output_dir = project_root / "data" / "processed"
    output_file = output_dir / "big_mac_processed.csv"

    big_mac = pd.read_csv(raw_file)
    processed = process_big_mac_index(big_mac)

    output_dir.mkdir(parents=True, exist_ok=True)
    processed.to_csv(output_file, index=False)

    print(f"Processed records: {len(processed)}")
    print(f"Markets: {processed['iso_a3'].nunique()}")
    print(
        f"Date range: {processed['date'].min().date()} – "
        f"{processed['date'].max().date()}"
    )
    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    main()
