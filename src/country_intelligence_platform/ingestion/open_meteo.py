"""Module that takes daily weather info and calculates monthly average.
We use the country's capital coordinates for that info (bad for large countries like Russia lol)
For each country, collect:
- Average temperature (°C)
- Minimum temperature (°C)
- Maximum temperature (°C)
- Precipitation (mm)
- Average relative humidity (%)"""
import time
import httpx
import pandas as pd

BASE_URL = "https://archive-api.open-meteo.com/v1/archive"


def fetch_weather(
    latitude: float,
    longitude: float,
    start_date: str = "2021-01-01",
    end_date: str = "2025-12-31",
) -> pd.DataFrame:

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": (
            "temperature_2m_mean,"
            "temperature_2m_min,"
            "temperature_2m_max,"
            "precipitation_sum,"
            "relative_humidity_2m_mean"
        ),
        "timezone": "auto",
    }
    # The API is very sensitive to fast requests, we need a delay
    for attempt in range(4):
        try:
            response = httpx.get(BASE_URL, params=params, timeout=60.0)
            response.raise_for_status()
            break
        except httpx.HTTPStatusError as e:
            if e.response.status_code != 429 or attempt == 3:
                raise

            wait_time = 30 * (2 ** attempt)
            print(f"Rate limited. Retrying in {wait_time}s...")
            time.sleep(wait_time)

    daily = response.json()["daily"]
    df = pd.DataFrame(daily)

    df["time"] = pd.to_datetime(df["time"])
    df["year"] = df["time"].dt.year
    df["month"] = df["time"].dt.month

    # First calculate monthly values for each individual year.
    yearly_monthly = (
        df.groupby(["year", "month"])
        .agg(
            avg_temperature=("temperature_2m_mean", "mean"),
            min_temperature=("temperature_2m_min", "mean"),
            max_temperature=("temperature_2m_max", "mean"),
            precipitation=("precipitation_sum", "sum"),
            avg_humidity=("relative_humidity_2m_mean", "mean"),
        )
        .reset_index()
    )

    # Then calculate the average monthly climate across all years.
    monthly = (
        yearly_monthly.groupby("month")
        .agg(
            avg_temperature=("avg_temperature", "mean"),
            min_temperature=("min_temperature", "mean"),
            max_temperature=("max_temperature", "mean"),
            precipitation=("precipitation", "mean"),
            avg_humidity=("avg_humidity", "mean"),
        )
        .reset_index()
    )

    return monthly

