"""Retrieve travel articles from English Wikivoyage."""

import httpx
from urllib.parse import quote

API_URL = "https://en.wikivoyage.org/w/api.php"

def fetch_article(title: str) -> dict:
    """Fetch a Wikivoyage article and return its HTML and metadata."""
    params = {
        "action": "parse",
        "page": title,
        "prop": "text|revid",
        "format": "json",
        "formatversion": 2,
    }
    headers = {"User-Agent": "CountryIntelligencePlatform/0.1 (educational project)"}

    response = httpx.get(
        API_URL,
        params=params,
        headers=headers,
        timeout=30.0,
    )
    response.raise_for_status()
    data = response.json()
    if "error" in data:
        raise ValueError(f"Wikivoyage API error: {data['error']}")

    article = data["parse"]
    return {
        "title": article["title"],
        "page_id": article["pageid"],
        "revision_id": article["revid"],
        "html": article["text"],
        "source_url": (
            "https://en.wikivoyage.org/wiki/"
            f"{quote(article['title'].replace(' ', '_'))}"
        ),
    }
