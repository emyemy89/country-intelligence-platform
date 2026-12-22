import pandas as pd
import pytest
from country_intelligence_platform.processing.countries import process_countries
from country_intelligence_platform.validation.expectations import validate_countries

@pytest.fixture
def countries_data() -> pd.DataFrame:
    return pd.DataFrame({
        " Country_Code ": [" swe "],
        "name": [" Sweden "],
        "capital": [" Stockholm "],
        "population": ["10000000"],
        "area": ["450000"],
        "latitude": ["60"],
        "longitude": ["15"],
    })

def test_process_countries(countries_data: pd.DataFrame):
    result = process_countries(countries_data)

    assert len(result) == 1
    assert result.loc[0, "country_code"] == "SWE"
    assert result.loc[0, "name"] == "Sweden"
    assert result.loc[0, "population"] == 10000000
    assert result.loc[0, "area"] == 450000
    assert result.loc[0, "latitude"] == 60
    assert result.loc[0, "longitude"] == 15
    assert result.loc[0, "capital"] == "Stockholm"  # ADD THIS
