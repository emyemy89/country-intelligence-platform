"""Fetch weather data for all countries and save it to data/raw."""

from pathlib import Path
import pandas as pd
from country_intelligence_platform.ingestion.open_meteo import fetch_weather


def main():
    project_root = Path(__file__).resolve().parents[1]
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    countries_file = raw_dir / "countries.csv"
    countries = pd.read_csv(countries_file)

    weather_data = []
    failed_countries = []

    for _, country in countries.iterrows():
        country_code = country["country_code"]
        country_name = country["name"]
        latitude = country["latitude"]
        longitude = country["longitude"]

        if pd.isna(latitude) or pd.isna(longitude):
            failed_countries.append(country_name)
            continue
        try:
            weather = fetch_weather(latitude, longitude)
            weather["country_code"] = country_code
            weather["country_name"] = country_name
            weather_data.append(weather)
            print(f"Fetched weather: {country_name}")

        except Exception as e:
            print(f"Failed: {country_name} - {e}")
            failed_countries.append(country_name)

    if weather_data:
        result = pd.concat(weather_data, ignore_index=True)
        output_file = raw_dir / "country_weather.csv"
        result.to_csv(output_file, index=False)
        print(f"\nSaved {len(result)} rows to {output_file}")
    print(f"Failed countries: {len(failed_countries)}")
    if failed_countries:
        print(failed_countries)

if __name__ == "__main__":
    main()
