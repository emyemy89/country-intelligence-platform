import pandas as pd
import pytest
from country_intelligence_platform.validation.expectations import validate_big_mac_index
from country_intelligence_platform.processing.big_mac import process_big_mac_index

@pytest.fixture
def big_mac_data() -> pd.DataFrame:
    return pd.DataFrame({
        "date": ["2024-01-01"],
        "iso_a3": [" swe "],
        "currency_code": [" sek "],
        "name": [" Sweden "],
        "local_price": ["60"],
        "dollar_ex": ["10"],
        "dollar_price": ["6"],

    })

def test_process_big_mac_index(big_mac_data: pd.DataFrame):
    result = process_big_mac_index(big_mac_data)

    assert len(result) == 1
    assert result.loc[0, "iso_a3"] == "SWE"
    assert result.loc[0, "currency_code"] == "SEK"
    assert result.loc[0, "name"] == "Sweden"
    assert result.loc[0, "date"] == pd.Timestamp("2024-01-01")
    assert result.loc[0, "local_price"] == 60
    assert result.loc[0, "dollar_ex"] == 10
    assert result.loc[0, "dollar_price"] == 6

def test_missing_iso_a3(big_mac_data: pd.DataFrame):
    big_mac_data["iso_a3"] = None

    with pytest.raises(ValueError, match="missing values in iso_a3"):
        process_big_mac_index(big_mac_data)

def test_missing_currency_code(big_mac_data: pd.DataFrame):
    big_mac_data["currency_code"] = None

    with pytest.raises(ValueError, match="missing values in currency_code"):
        process_big_mac_index(big_mac_data)

def test_missing_name(big_mac_data: pd.DataFrame):
    big_mac_data["name"] = None

    with pytest.raises(ValueError, match="missing values in name"):
        process_big_mac_index(big_mac_data)

def test_missing_local_price(big_mac_data: pd.DataFrame):
    big_mac_data["local_price"] = None

    with pytest.raises(ValueError, match="missing values in local_price"):
        process_big_mac_index(big_mac_data)

def test_negative_local_price(big_mac_data: pd.DataFrame):
    big_mac_data["local_price"] = -60

    with pytest.raises(ValueError, match="non-positive values in local_price"):
        process_big_mac_index(big_mac_data)

def test_missing_date(big_mac_data: pd.DataFrame):
    big_mac_data["date"] = None

    with pytest.raises(ValueError, match="missing values in date"):
        process_big_mac_index(big_mac_data)

def test_missing_dollar_ex(big_mac_data: pd.DataFrame):
    big_mac_data["dollar_ex"] = None

    with pytest.raises(ValueError, match="missing values in dollar_ex"):
        process_big_mac_index(big_mac_data)

def test_negative_dollar_ex(big_mac_data: pd.DataFrame):
    big_mac_data["dollar_ex"] = -10

    with pytest.raises(ValueError, match="non-positive values in dollar_ex"):
        process_big_mac_index(big_mac_data)

def test_missing_dollar_price(big_mac_data: pd.DataFrame):
    big_mac_data["dollar_price"] = None

    with pytest.raises(ValueError, match="missing values in dollar_price"):
        process_big_mac_index(big_mac_data)

def test_negative_dollar_price(big_mac_data: pd.DataFrame):
    big_mac_data["dollar_price"] = -6

    with pytest.raises(ValueError, match="non-positive values in dollar_price"):
        process_big_mac_index(big_mac_data)

def test_invalid_date(big_mac_data: pd.DataFrame):
    big_mac_data["date"] = "invalid-date"

    with pytest.raises(ValueError, match="missing values in date"):
        process_big_mac_index(big_mac_data)

def test_zero_local_price(big_mac_data: pd.DataFrame):
    big_mac_data["local_price"] = 0

    with pytest.raises(ValueError, match="non-positive values in local_price"):
        process_big_mac_index(big_mac_data)

def test_zero_dollar_ex(big_mac_data: pd.DataFrame):
    big_mac_data["dollar_ex"] = 0

    with pytest.raises(ValueError, match="non-positive values in dollar_ex"):
        process_big_mac_index(big_mac_data)

def test_zero_dollar_price(big_mac_data: pd.DataFrame):
    big_mac_data["dollar_price"] = 0

    with pytest.raises(ValueError, match="non-positive values in dollar_price"):
        process_big_mac_index(big_mac_data)

def test_duplicate_country_date(big_mac_data: pd.DataFrame):
    duplicated_data = pd.concat(
        [big_mac_data, big_mac_data],
        ignore_index=True
    )

    with pytest.raises(ValueError, match="Duplicate market-date"):
        process_big_mac_index(duplicated_data)

def test_valid_big_mac_index(big_mac_data: pd.DataFrame):
    processed = process_big_mac_index(big_mac_data)

    result = validate_big_mac_index(processed)

    assert result["success"]

@pytest.mark.parametrize("column", [
    "local_price",
    "dollar_ex",
    "dollar_price",
])
def test_invalid_price_validation(big_mac_data: pd.DataFrame, column: str):
    processed = process_big_mac_index(big_mac_data)
    processed[column] = -1

    result = validate_big_mac_index(processed)

    assert not result["success"]

    found_error = False

    for check in result["results"]:
        if check["column"] == column:
            if not check["success"]:
                found_error = True

    assert found_error

def test_duplicate_country_date_validation(big_mac_data: pd.DataFrame):
    processed = process_big_mac_index(big_mac_data)

    duplicated_data = pd.concat(
        [processed, processed],
        ignore_index=True
    )

    result = validate_big_mac_index(duplicated_data)

    assert not result["success"]

    found_error = False

    for check in result["results"]:
        if check["expectation"] == "expect_compound_columns_to_be_unique":
            if not check["success"]:
                found_error = True

    assert found_error

def test_sorting(big_mac_data: pd.DataFrame):
    earlier_record = big_mac_data.copy()
    earlier_record["date"] = "2023-01-01"

    norway_record = big_mac_data.copy()
    norway_record["iso_a3"] = "NOR"
    norway_record["name"] = "Norway"
    norway_record["currency_code"] = "NOK"

    unsorted_data = pd.concat(
        [big_mac_data, earlier_record, norway_record],
        ignore_index=True
    )

    result = process_big_mac_index(unsorted_data)

    assert result["iso_a3"].tolist() == ["NOR", "SWE", "SWE"]
    assert result.loc[1, "date"] == pd.Timestamp("2023-01-01")
    assert result.loc[2, "date"] == pd.Timestamp("2024-01-01")