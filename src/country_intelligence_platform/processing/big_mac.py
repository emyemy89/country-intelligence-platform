"""Transform and validate Big Mac Index data."""

import pandas as pd


def process_big_mac_index(big_mac: pd.DataFrame) -> pd.DataFrame:
    big_mac = big_mac.copy()
    # Normalize column names.
    big_mac.columns = big_mac.columns.str.strip().str.lower()
    # Normalize identifiers and names.
    for column in ["iso_a3", "currency_code", "name"]:
        big_mac[column] = (
            big_mac[column]
            .astype("string")
            .str.strip()
        )
    big_mac["iso_a3"] = big_mac["iso_a3"].str.upper()
    big_mac["currency_code"] = big_mac["currency_code"].str.upper()
    # Convert dates and numeric columns.
    big_mac["date"] = pd.to_datetime(big_mac["date"], errors="coerce")

    numeric_columns = [
        column
        for column in big_mac.columns
        if column not in [
            "date",
            "iso_a3",
            "currency_code",
            "name",
        ]
    ]
    for column in numeric_columns:
        big_mac[column] = pd.to_numeric(big_mac[column], errors="coerce",)
    # Replace empty strings with missing values.
    big_mac = big_mac.replace(r"^\s*$", pd.NA, regex=True)

    # Validate required identifiers.
    required_columns = [
        "date",
        "iso_a3",
        "currency_code",
        "name",
        "local_price",
        "dollar_ex",
        "dollar_price",
    ]

    for column in required_columns:
        if big_mac[column].isna().any():
            raise ValueError(
                f"Big Mac data contains missing values in {column}."
            )

    # Prices and exchange rates must be positive.
    positive_columns = ["local_price", "dollar_ex", "dollar_price",]

    for column in positive_columns:
        if (big_mac[column] <= 0).any():
            raise ValueError(f"Big Mac data contains non-positive values in {column}.")

    # Each market should have at most one observation per date.
    duplicates = big_mac.duplicated(
        subset=["iso_a3", "date"],
        keep=False,
    )

    if duplicates.any():
        duplicate_records = big_mac.loc[duplicates, ["iso_a3", "name", "date"]]

        raise ValueError(
            "Duplicate market-date records found:\n"
            f"{duplicate_records.to_string(index=False)}"
        )

    return big_mac.sort_values(
        ["iso_a3", "date"]
    ).reset_index(drop=True)
