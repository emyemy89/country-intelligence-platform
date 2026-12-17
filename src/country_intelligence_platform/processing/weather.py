"""Transform and validate monthly country weather data."""

import pandas as pd


def process_weather(weather: pd.DataFrame) -> pd.DataFrame:
    weather = weather.copy()
    # Normalize column names.
    weather.columns = weather.columns.str.strip().str.lower()
    # Normalize country identifiers.
    weather["country_code"] = (
        weather["country_code"]
        .astype("string")
        .str.strip()
        .str.upper()
    )
    weather["country_name"] = (
        weather["country_name"]
        .astype("string")
        .str.strip()
    )
    # Convert numeric columns.
    numeric_columns = [
        "month",
        "avg_temperature",
        "min_temperature",
        "max_temperature",
        "precipitation",
        "avg_humidity",
    ]
    for column in numeric_columns:
        weather[column] = pd.to_numeric(
            weather[column],
            errors="coerce",
        )
    # Replace empty strings with missing values.
    weather = weather.replace(r"^\s*$", pd.NA, regex=True)

    # Validate required identifiers.
    if weather["country_name"].isna().any():
        raise ValueError("Weather data contains missing country names.")
    if weather["month"].isna().any():
        raise ValueError("Weather data contains missing month values.")
    if not weather["month"].between(1, 12).all():
        raise ValueError("Month values must be between 1 and 12.")
    # Each country should have at most one record per month.
    duplicates = weather.duplicated(
        subset=["country_name", "month"],
        keep=False,
    )

    if duplicates.any():
        duplicate_records = weather.loc[
            duplicates, ["country_name", "month"]
        ]
        raise ValueError(
            "Duplicate country-month records found:\n"
            f"{duplicate_records.to_string(index=False)}"
        )

    weather = weather.reset_index(drop=True)

    return weather
