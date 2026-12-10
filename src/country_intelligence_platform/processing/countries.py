"""Process country data"""
import re
import unicodedata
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
    # Exclude records without a valid country identifier.
    countries = countries.dropna(subset=["country_code"])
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


def normalize_country_name(name: str) -> str:
    """Normalize country names to make matching more reliable."""

    if pd.isna(name):
        return ""

    name = unicodedata.normalize("NFKD", str(name))
    name = "".join(
        char for char in name
        if not unicodedata.combining(char)
    )

    name = name.casefold()
    name = re.sub(r"[^a-z0-9]+", " ", name)

    return name.strip()

# Manually name them
ADVISORY_NAME_OVERRIDES = {
    # Alternative country names
    "the bahamas": "BHS",
    "brunei darussalam": "BRN",
    "cote d ivoire": "CIV",
    "czech republic": "CZE",
    "the gambia": "GMB",
    "burma": "MMR",
    "nauru": "NRU",

    # Territories / regional advisories
    "gaza strip": "PSE",
    "west bank": "PSE",

    # Mexico: state-level advisories
    "aguascalientes": "MEX",
    "baja california": "MEX",
    "baja california sur": "MEX",
    "campeche": "MEX",
    "chiapas": "MEX",
    "chihuahua": "MEX",
    "coahuila": "MEX",
    "colima": "MEX",
    "durango": "MEX",
    "guanajuato": "MEX",
    "guerrero": "MEX",
    "hidalgo": "MEX",
    "jalisco": "MEX",
    "mexico city": "MEX",
    "michoacan": "MEX",
    "morelos": "MEX",
    "nayarit": "MEX",
    "nuevo leon": "MEX",
    "oaxaca": "MEX",
    "puebla": "MEX",
    "queretaro": "MEX",
    "quintana roo": "MEX",
    "san luis potosi": "MEX",
    "sinaloa": "MEX",
    "sonora": "MEX",
    "tabasco": "MEX",
    "tamaulipas": "MEX",
    "tlaxcala": "MEX",
    "veracruz": "MEX",
    "yucatan": "MEX",
    "zacatecas": "MEX",
# Countries missing due to naming differences
    "republic of the congo": "COG",
    "democratic republic of the congo": "COD",

    # Territories with their own ISO-3 codes
    "bonaire": "BES",
    "cocos islands": "CCK",
    "french southern territories": "ATF",
    "saint helena": "SHN",
    "south georgia and the south sandwich islands": "SGS",
    "u s virgin islands": "VIR",

    # Territories belonging to a shared ISO-3 entity
    "saba": "BES",
    "sint eustatius": "BES",

    # Autonomous or overseas regions mapped to their parent country
    "azores": "PRT",
    "madeira islands": "PRT",
    "canary islands": "ESP",
    "clipperton island": "FRA",
    "glorioso islands": "ATF",
    "jan mayen": "SJM",
    "svalbard": "SJM",
    "juan de nova island": "ATF",
}

def process_advisories(
    advisories: pd.DataFrame,
    countries: pd.DataFrame,
) -> pd.DataFrame:
    """Add ISO-3 country codes to travel advisory records."""
    advisories = advisories.copy()
    countries = countries.copy()
    # Build a normalized country-name-to-ISO-3 lookup.
    countries["normalized_name"] = countries["name"].apply(
        normalize_country_name
    )
    # Avoid silently mapping ambiguous country names.
    duplicates = countries[
        countries["normalized_name"].duplicated(keep=False)
    ]
    if not duplicates.empty:
        raise ValueError(
            "Ambiguous country names found: "
            f"{duplicates['name'].tolist()}"
        )
    country_lookup = countries.set_index("normalized_name")["country_code"]
    # Match advisory country names to ISO-3 codes.
    advisories["normalized_name"] = advisories["country_name"].apply(normalize_country_name)
    advisories["country_code"] = (
        advisories["normalized_name"]
        .map(country_lookup)
    )

    # Apply explicit mappings for names not found in REST Countries.
    advisories["country_code"] = advisories["country_code"].fillna(
        advisories["normalized_name"].map(ADVISORY_NAME_OVERRIDES)
    )
    # Keep the original country names and remove the temporary column.
    advisories = advisories.drop(columns=["normalized_name"])
    return advisories

