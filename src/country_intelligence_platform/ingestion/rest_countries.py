"""This module does the following:
1. Fetch all countries.
2. Extract relevant fields.
3. Normalize the response into a consistent structure.
4. Return a Pandas DataFrame"""

import os
import httpx
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.restcountries.com/countries/v5"

FIELDS = (
     "names.common," "codes.alpha_3," "capitals," "region," "population,"
    "area.kilometers," "borders," "coordinates.lat," "coordinates.lng"
)

def fetch_countries() -> pd.DataFrame:
    """Fetch and normalize country information from REST Countries."""
    api_key = os.getenv("REST_COUNTRIES_API_KEY")
    if not api_key:
        raise ValueError("REST_COUNTRIES_API_KEY is missing from .env")

    headers = {"Authorization": f"Bearer {api_key}"}

    records = []
    offset = 0
    limit = 100

    with httpx.Client(timeout=30.0) as client:
        while True:
            response = client.get(
                BASE_URL,
                headers=headers,
                params={
                    "limit": limit,
                    "offset": offset,
                    "response_fields": FIELDS,
                },
            )
            response.raise_for_status()
            payload = response.json()
            data = payload["data"]
            countries = data["objects"]

            for country in countries:
                capitals = country.get("capitals") or []
                capital = capitals[0] if capitals else {}
                coordinates = country.get("coordinates") or {}
                records.append({
                    "country_code": country.get("codes", {}).get("alpha_3"),
                    "name": country.get("names", {}).get("common"),
                    "capital": capital.get("name"),
                    "region": country.get("region"),
                    "population": country.get("population"),
                    "area": country.get("area", {}).get("kilometers"),
                    "latitude": coordinates.get("lat"),
                    "longitude": coordinates.get("lng"),
                    "borders": country.get("borders") or [],
                })
            if not data["meta"]["more"]:
                break
            offset += limit
    return pd.DataFrame(records)
