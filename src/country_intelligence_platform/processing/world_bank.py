"""Transform and validate World Bank price-level data."""

import pandas as pd

def process_price_levels(price_levels: pd.DataFrame) -> pd.DataFrame:
    price_levels = price_levels.copy()
    # Normalize column names.
    price_levels.columns = price_levels.columns.str.strip().str.lower()

    # Normalize country identifiers.
    price_levels["country_code"] = (
        price_levels["country_code"]
        .astype("string")
        .str.strip()
        .str.upper()
    )
    price_levels["country_name"] = (
        price_levels["country_name"]
        .astype("string")
        .str.strip()
    )
    # Convert numeric columns.
    price_levels["year"] = pd.to_numeric(price_levels["year"], errors="coerce")

    price_levels["price_level_index"] = pd.to_numeric(
        price_levels["price_level_index"], errors="coerce"
    )

    # Replace empty strings with missing values.
    price_levels = price_levels.replace(r"^\s*$", pd.NA, regex=True)

    # Validate required fields.
    if price_levels["country_code"].isna().any():
        raise ValueError("Missing country codes found.")
    if price_levels["country_name"].isna().any():
        raise ValueError("Missing country names found.")
    if price_levels["year"].isna().any():
        raise ValueError("Missing or invalid years found.")
    if price_levels["price_level_index"].isna().any():
        raise ValueError("Missing price-level values found.")
    # Ensure years are integers.
    price_levels["year"] = price_levels["year"].astype(int)

    # Price-level index should be positive.
    if (price_levels["price_level_index"] <= 0).any():
        raise ValueError("Price-level index must be positive.")
    # Each country should have at most one observation per year.
    duplicates = price_levels.duplicated(
        subset=["country_code", "year"],
        keep=False,
    )

    if duplicates.any():
        duplicate_records = price_levels.loc[
            duplicates, ["country_code", "country_name", "year"]
        ]
        raise ValueError(
            "Duplicate country-year records found:\n"
            f"{duplicate_records.to_string(index=False)}"
        )

    return price_levels.reset_index(drop=True)
