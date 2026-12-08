
import pandas as pd

from country_intelligence_platform.ingestion.rest_countries import fetch_countries


def test_fetch_countries(monkeypatch):
    mock_data = [
        {
            "cca3": "SWE",
            "name": {"common": "Sweden"},
            "capital": ["Stockholm"],
            "region": "Europe",
            "population": 10000000,
            "area": 450000,
            "borders": ["FIN", "NOR"],
            "capitalInfo": {"latlng": [59.33, 18.06]},
        },
        {
            "cca3": "ISL",
            "name": {"common": "Iceland"},
            "capital": ["Reykjavik"],
            "region": "Europe",
            "population": 370000,
            "area": 103000,
            "borders": [],
            "capitalInfo": {},
        },
    ]

    class MockResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return mock_data

    def mock_get(*args, **kwargs):
        return MockResponse()

    monkeypatch.setattr(
        "country_intelligence.ingestion.rest_countries.httpx.get",
        mock_get,
    )

    df = fetch_countries()

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert df["country_code"].is_unique
    assert df["country_code"].notna().all()
    assert df.loc[0, "name"] == "Sweden"
    assert df.loc[0, "latitude"] == 59.33
    assert df.loc[1, "latitude"] is None or pd.isna(df.loc[1, "latitude"])
