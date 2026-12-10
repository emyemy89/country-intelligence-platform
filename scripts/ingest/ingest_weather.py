
"""Fetch weather data for all countries and save it to data/raw."""

from pathlib import Path
import pandas as pd
from country_intelligence_platform.ingestion.open_meteo import fetch_weather


def main():
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    countries_file = raw_dir / "countries.csv"
    output_file = raw_dir / "country_weather.csv"
    countries = pd.read_csv(countries_file)
    countries = countries.dropna(subset=["country_code"])
    # Load previously collected weather data, if available.
    if output_file.exists():
        weather_data = pd.read_csv(output_file)
        completed_countries = set(
            weather_data["country_code"].dropna().astype(str)
        )
        print(f"Already completed: {len(completed_countries)} countries")
    else:
        weather_data = pd.DataFrame()
        completed_countries = set()
    for _, country in countries.iterrows():
        country_code = country["country_code"]
        country_name = country["name"]

        # Skip countries already collected.
        if country_code in completed_countries:
            print(f"Skipping {country_name}: already collected")
            continue

        latitude = country["latitude"]
        longitude = country["longitude"]

        if pd.isna(latitude) or pd.isna(longitude):
            print(f"Skipping {country_name}: missing coordinates")
            continue

        try:
            weather = fetch_weather(latitude, longitude)

            weather["country_code"] = country_code
            weather["country_name"] = country_name

            # Append new results.
            weather_data = pd.concat(
                [weather_data, weather],
                ignore_index=True,
            )

            # Save immediately after each successful country.
            weather_data.to_csv(output_file, index=False)

            completed_countries.add(country_code)

            print(f"Fetched and saved weather: {country_name}")

        except Exception as e:
            print(f"Failed: {country_name} - {e}")

    print(f"\nCompleted countries: {len(completed_countries)}")
    print(f"Output saved to: {output_file}")


if __name__ == "__main__":
    main()
