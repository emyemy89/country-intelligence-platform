"""Fetch and normalize country travel advisories."""

import httpx
import pandas as pd

BASE_URL = (
    "https://services6.arcgis.com/R6wlO6UHmSzqm9Vs/"
    "ArcGIS/rest/services/Travel_Advisory_Levels_viewOnlyVectors/"
    "FeatureServer/0/query"
)


LEVEL_LABELS = {
    1: "Exercise Normal Precautions",
    2: "Exercise Increased Caution",
    3: "Reconsider Travel",
    4: "Do Not Travel",
    10: "Exercise Normal Precautions - Contains Areas with Higher Security Risk",
    20: "Exercise Increased Caution - Contains Areas with Higher Security Risk",
    30: "Reconsider Travel - Contains Areas with Higher Security Risk",
}



def fetch_travel_advisories() -> pd.DataFrame:
    params = {
        "where": "1=1",
        "outFields": "NAME,LEVEL_,URL,ADVDATE",
        "returnGeometry": "false",
        "f": "json",
    }

    response = httpx.get(BASE_URL, params=params, timeout=30.0)
    response.raise_for_status()
    payload = response.json()

    if "error" in payload:
        raise RuntimeError(f"ArcGIS API error: {payload['error']}")

    records = []

    for feature in payload.get("features", []):
        attributes = feature["attributes"]
        level = attributes.get("LEVEL_")
        advisory_date = attributes.get("ADVDATE")

        if advisory_date is not None:
            advisory_date = pd.to_datetime(
                advisory_date,
                unit="ms",
                utc=True,
            ).date().isoformat()

        records.append({
            "country_name": attributes.get("NAME"),
            "advisory_level": level,
            "advisory_label": LEVEL_LABELS.get(
                level,
                f"Other advisory code: {level}",
            ),
            "advisory_date": advisory_date,
            "advisory_url": attributes.get("URL"),
        })

    return pd.DataFrame(records)