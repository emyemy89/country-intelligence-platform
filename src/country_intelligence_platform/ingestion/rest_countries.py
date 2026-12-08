"""This module does the following:
1. Fetch all countries.
2. Extract relevant fields.
3. Normalize the response into a consistent structure.
4. Return a Pandas DataFrame"""

import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("REST_COUNTRIES_API_KEY")


import httpx
import pandas as pd

BASE_URL = "https://restcountries.com/v3.1/all"

FIELDS = (
    "name,cca3,capital,region,population,area,borders,capitalInfo"
)

def fetch_countries() -> pd.DataFrame:
    """Fetch and normalize country information from REST Countries."""
    response = httpx.get(
        BASE_URL,
        params={"fields": FIELDS},
        timeout=30.0,
    )
    response.raise_for_status()
    countries = response.json()
    records = []

    for country in countries:
        capital_info = country.get("capitalInfo") or {}
        coordinates = capital_info.get("latlng") or []
        records.append({
            "country_code": country.get("cca3"),
            "name": country.get("name", {}).get("common"),
            "capital": (country.get("capital") or [None])[0],
            "region": country.get("region"),
            "population": country.get("population"),
            "area": country.get("area"),
            "latitude": coordinates[0] if len(coordinates) > 0 else None,
            "longitude": coordinates[1] if len(coordinates) > 1 else None,
            "borders": country.get("borders") or [],
        })
    df = pd.DataFrame(records)
    return df
