"""Test Wikivoyage article ingestion."""

from country_intelligence_platform.ingestion.wikivoyage import fetch_article

def main():
    article = fetch_article("Portugal")

    print(f"Title: {article['title']}")
    print(f"Page ID: {article['page_id']}")
    print(f"Revision ID: {article['revision_id']}")
    print(f"Source: {article['source_url']}")
    print(f"HTML length: {len(article['html'])} characters")

    print("\nFirst 1000 characters of HTML:")
    print(article["html"][:1000])


if __name__ == "__main__":
    main()
