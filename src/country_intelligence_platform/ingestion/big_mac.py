"""Download and load The Economist's Big Mac Index dataset."""

from io import BytesIO
import httpx
import pandas as pd

BASE_URL = (
    "https://raw.githubusercontent.com/TheEconomist/"
    "big-mac-data/master/output-data/big-mac-full-index.csv"
)

REQUIRED_COLUMNS = [
    "date",
    "iso_a3",
    "currency_code",
    "name",
    "local_price",
    "dollar_ex",
    "dollar_price",
    "USD_raw",
    "USD_adjusted",
]


def fetch_big_mac_index() -> pd.DataFrame:
    response = httpx.get(BASE_URL, timeout=60.0)
    response.raise_for_status()
    df = pd.read_csv(BytesIO(response.content))
    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]
    if missing_columns:
        raise ValueError(f"Big Mac dataset is missing expected columns: {missing_columns}")
    df["date"] = pd.to_datetime(df["date"])

    return df
