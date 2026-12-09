
"""Fetch country price-level data from the World Bank API
Interpretation:
- 50 means the country's general price level is approximately half the US level.
- 100 means approximately the US level.
- 150 means approximately 50% higher than the US level.
"""

import httpx
import pandas as pd

BASE_URL = "https://api.worldbank.org/v2/country/all/indicator/PA.NUS.GDP.PLI"


def fetch_price_levels(
    start_year: int = 2015,
    end_year: int = 2025,
) -> pd.DataFrame:

    params = {
        "format": "json",
        "date": f"{start_year}:{end_year}",
        "per_page": 20000,
    }
    response = httpx.get(BASE_URL, params=params, timeout=60.0)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list) or len(payload) < 2:
        raise RuntimeError(f"Unexpected World Bank response: {payload}")

    observations = payload[1]
    if observations is None:
        return pd.DataFrame(
            columns=[
                "country_code",
                "country_name",
                "year",
                "price_level_index",
            ]
        )
    records = []
    for item in observations:
        value = item.get("value")
        # Ignore observations without a reported value.
        if value is None:
            continue
        records.append({
            "country_code": item.get("countryiso3code"),
            "country_name": item["country"]["value"],
            "year": int(item["date"]),
            "price_level_index": value,
        })
    return pd.DataFrame(records)
