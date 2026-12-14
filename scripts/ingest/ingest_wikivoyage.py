"""Test Wikivoyage article ingestion and section extraction."""

from country_intelligence_platform.ingestion.wikivoyage import fetch_article
from country_intelligence_platform.processing.documents import extract_sections


def main():
    article = fetch_article("Portugal")
    sections = extract_sections(article["html"])
    print(f"Article: {article['title']}")
    print(f"Extracted sections: {len(sections)}")
    for section in sections:
        print(f"\n--- {section['section_title']} ---")
        print(section["text"][:500])


if __name__ == "__main__":
    main()
