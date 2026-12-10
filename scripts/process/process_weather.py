from pathlib import Path
import pandas as pd
from country_intelligence_platform.processing.weather import process_weather


def main():
    project_root = Path(__file__).resolve().parents[2]
    raw_file = project_root / "data" / "raw" / "country_weather.csv"
    output_dir = project_root / "data" / "processed"
    output_file = output_dir / "weather_processed.csv"

    weather = pd.read_csv(raw_file)

    processed = process_weather(weather)

    output_dir.mkdir(parents=True, exist_ok=True)
    processed.to_csv(output_file, index=False)

    print(f"Processed records: {len(processed)}")
    print(f"Countries/locations: {processed['country_name'].nunique()}")
    print(f"Missing country codes: {processed['country_code'].isna().sum()}")
    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    main()
