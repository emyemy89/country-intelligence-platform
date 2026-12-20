import pandas as pd
import pytest
from country_intelligence_platform.validation.expectations import validate_weather
from country_intelligence_platform.processing.weather import process_weather


@pytest.fixture
def weather_data():
    return pd.DataFrame({
        " Country_Code ": [" swe "],
        "country_name": [" Sweden "],
        "month": ["1"],
        "avg_temperature": ["2.5"],
        "min_temperature": ["-1"],
        "max_temperature": ["5"],
        "precipitation": ["20"],
        "avg_humidity": ["80"],
    })


def test_process_weather(weather_data):
    result = process_weather(weather_data)

    assert len(result) == 1
    assert result.loc[0, "country_code"] == "SWE"
    assert result.loc[0, "country_name"] == "Sweden"
    assert result.loc[0, "month"] == 1
    assert result.loc[0, "avg_temperature"] == 2.5

def test_invalid_month(weather_data):
    weather_data["month"] = 13

    with pytest.raises(ValueError, match="Month values"):
        process_weather(weather_data)

def test_missing_country_name(weather_data):
    weather_data["country_name"] = None

    with pytest.raises(ValueError, match="missing country names"):
        process_weather(weather_data)

def test_duplicate_country_month(weather_data):
    duplicated_data = pd.concat(
        [weather_data, weather_data],
        ignore_index=True
    )

    with pytest.raises(ValueError, match="Duplicate country-month"):
        process_weather(duplicated_data)

def test_invalid_temperature(weather_data):
    processed = process_weather(weather_data)

    processed["avg_temperature"] = 100

    result = validate_weather(processed)

    assert not result["success"]

    found_error = False

    for check in result["results"]:
        if check["column"] == "avg_temperature":
            if not check["success"]:
                found_error = True

    assert found_error

def test_invalid_precipitation(weather_data):
    processed = process_weather(weather_data)

    processed["precipitation"] = -10

    result = validate_weather(processed)

    assert not result["success"]
    found_error = False

    for check in result["results"]:
        if check["column"] == "precipitation":
            if not check["success"]:
                found_error = True

    assert found_error