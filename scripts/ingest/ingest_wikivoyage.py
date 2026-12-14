"""Test Wikivoyage article ingestion and section extraction."""

from country_intelligence_platform.ingestion.wikivoyage import fetch_article
from country_intelligence_platform.processing.documents import extract_sections, chunk_sections, validate_chunks


def main():
    article = fetch_article("Portugal")
    sections = extract_sections(article["html"])
    print(f"Article: {article['title']}")
    print(f"Extracted sections: {len(sections)}")
    for section in sections:
        print(f"\n--- {section['section_title']} ---")
        print(section["text"][:500])

    chunks = chunk_sections(sections)
    validate_chunks(chunks)
    print(f"Generated chunks: {len(chunks)}")
    for chunk in chunks[:5]:
        print(f"\n--- {chunk['section_title']} ---")
        print(chunk["text"])


if __name__ == "__main__":
    main()
