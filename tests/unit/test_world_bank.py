import pandas as pd
import pytest

from country_intelligence_platform.processing.world_bank import process_price_levels
from country_intelligence_platform.validation.expectations import validate_price_levels

@pytest.fixture
def world_bank_data() -> pd.DataFrame:
    return pd.DataFrame({
        " Country_Code ": [" swe "],
        "country_name": [" Sweden "],
        "year": ["2024"],
        "price_level_index": ["1.25"],
    })

def test_process_price_levels(world_bank_data: pd.DataFrame):
    result = process_price_levels(world_bank_data)

    assert len(result) == 1
    assert result.loc[0, "country_code"] == "SWE"
    assert result.loc[0, "country_name"] == "Sweden"
    assert result.loc[0, "year"] == 2024
    assert result.loc[0, "price_level_index"] == 1.25

def test_missing_country_code(world_bank_data: pd.DataFrame):
    world_bank_data[" Country_Code "] = None

    with pytest.raises(ValueError, match="Missing country codes"):
        process_price_levels(world_bank_data)

def test_missing_country_name(world_bank_data: pd.DataFrame):
    world_bank_data["country_name"] = None

    with pytest.raises(ValueError, match="Missing country names"):
        process_price_levels(world_bank_data)

def test_missing_year(world_bank_data: pd.DataFrame):
    world_bank_data["year"] = None

    with pytest.raises(ValueError, match="Missing or invalid years"):
        process_price_levels(world_bank_data)

def test_invalid_year(world_bank_data: pd.DataFrame):
    world_bank_data["year"] = "abc"

    with pytest.raises(ValueError, match="Missing or invalid years"):
        process_price_levels(world_bank_data)

def test_missing_price_level_index(world_bank_data: pd.DataFrame):
    world_bank_data["price_level_index"] = None

    with pytest.raises(ValueError, match="Missing price-level values"):
        process_price_levels(world_bank_data)

def test_negative_price_level_index(world_bank_data: pd.DataFrame):
    world_bank_data["price_level_index"] = -1.25

    with pytest.raises(ValueError, match="Price-level index must be positive"):
        process_price_levels(world_bank_data)

def test_zero_price_level_index(world_bank_data: pd.DataFrame):
    world_bank_data["price_level_index"] = 0

    with pytest.raises(ValueError, match="Price-level index must be positive"):
        process_price_levels(world_bank_data)

def test_duplicate_country_year(world_bank_data: pd.DataFrame):
    duplicated_data = pd.concat(
        [world_bank_data, world_bank_data],
        ignore_index=True
    )

    with pytest.raises(ValueError, match="Duplicate country-year"):
        process_price_levels(duplicated_data)

def test_year_out_of_range(world_bank_data: pd.DataFrame):
    processed = process_price_levels(world_bank_data)
    processed["year"] = 2014
    result = validate_price_levels(processed)

    assert not result["success"]

    found_error = False

    for check in result["results"]:
        if check["column"] == "year":
            if not check["success"]:
                found_error = True
    
    assert found_error

def test_price_level_index_out_of_range(world_bank_data: pd.DataFrame):
    processed = process_price_levels(world_bank_data)
    processed["price_level_index"] = -5
    result = validate_price_levels(processed)

    assert not result["success"]

    found_error = False

    for check in result["results"]:
        if check["column"] == "price_level_index":
            if not check["success"]:
                found_error = True
    
    assert found_error

def test_duplicate_country_year_validation(world_bank_data: pd.DataFrame):
    processed = process_price_levels(world_bank_data)

    duplicated_data = pd.concat(
        [processed, processed],
        ignore_index=True
    )

    result = validate_price_levels(duplicated_data)

    assert not result["success"]

    found_error = False

    for check in result["results"]:
        if check["expectation"] == "expect_compound_columns_to_be_unique":
            if not check["success"]:
                found_error = True

    assert found_error

def test_valid_price_levels(world_bank_data: pd.DataFrame):
    processed = process_price_levels(world_bank_data)
    result = validate_price_levels(processed)

    assert result["success"]
