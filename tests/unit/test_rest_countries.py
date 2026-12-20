
import pandas as pd

from country_intelligence_platform.ingestion.rest_countries import fetch_countries


def test_fetch_countries(monkeypatch):
    monkeypatch.setenv("REST_COUNTRIES_API_KEY", "test-key")
    mock_data = {
        "data": {
            "objects": [
                {
                    "codes": {"alpha_3": "SWE"},
                    "names": {"common": "Sweden"},
                    "capitals": [{"name": "Stockholm"}],
                    "region": "Europe",
                    "population": 10000000,
                    "area": {"kilometers": 450000},
                    "borders": ["FIN", "NOR"],
                    "coordinates": {"lat": 59.33, "lng": 18.06},
                },
                {
                    "codes": {"alpha_3": "ISL"},
                    "names": {"common": "Iceland"},
                    "capitals": [{"name": "Reykjavik"}],
                    "region": "Europe",
                    "population": 370000,
                    "area": {"kilometers": 103000},
                    "borders": [],
                    "coordinates": {},
                },
            ],
            "meta": {"more": False},
        }
    }

    class MockResponse:
        def raise_for_status(self):
            pass
        def json(self):
            return mock_data

    class MockClient:
        def __init__(self, *args, **kwargs):
            pass
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
        def get(self, *args, **kwargs):
            return MockResponse()

    monkeypatch.setattr(
        "country_intelligence_platform.ingestion.rest_countries.httpx.Client",
        MockClient,
    )

    df = fetch_countries()

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df["country_code"].is_unique
    assert df["country_code"].notna().all()
    assert df.loc[0, "name"] == "Sweden"
    assert df.loc[0, "latitude"] == 59.33
    assert pd.isna(df.loc[1, "latitude"])
