"""Process country data"""
import pandas as pd

def process_countries(countries):
    """Process country travel advisory data"""
    countries = countries.copy()

    # Standardize column names.
    countries.columns = countries.columns.str.strip().str.lower()
    # Remove duplicate country records.
    countries = countries.drop_duplicates(subset="country_code")
    # Standardize country codes.
    countries["country_code"] = (
        countries["country_code"]
        .astype("string")
        .str.strip()
        .str.upper()
    )
    # Clean country names and capitals.
    countries["name"] = countries["name"].astype("string").str.strip()
    countries["capital"] = countries["capital"].astype("string").str.strip()
    # Convert numerical columns to appropriate types.
    numeric_columns = ["population", "area", "latitude", "longitude"]
    for column in numeric_columns:
        countries[column] = pd.to_numeric(countries[column], errors="coerce")
    # Replace empty strings with missing values.
    countries = countries.replace(r"^\s*$", pd.NA, regex=True)
    # Reset index after cleaning.
    countries = countries.reset_index(drop=True)

    return countries
