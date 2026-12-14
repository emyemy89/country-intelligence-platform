
import json
from pathlib import Path

from country_intelligence_platform.ingestion.wikivoyage import fetch_article
from country_intelligence_platform.processing.documents import (
    extract_sections,
    chunk_sections,
    validate_chunks,
)


def main():
    project_root = Path(__file__).resolve().parents[2]

    # 1. Retrieve the article
    article = fetch_article("Portugal")

    # 2. Extract sections and create chunks
    sections = extract_sections(article["html"])
    chunks = chunk_sections(sections)
    validate_chunks(chunks)

    # 3. Add metadata to every chunk
    records = []
    for index, chunk in enumerate(chunks):
        records.append({
            "doc_id": "wikivoyage_PRT",
            "country": "Portugal",
            "country_code": "PRT",
            "article_title": article["title"],
            "section_title": chunk["section_title"],
            "chunk_index": index,
            "text": chunk["text"],
            "source_url": article["source_url"],
            "revision_id": article["revision_id"],
        })

    # 4. Export as JSONL
    output_file = project_root / "data" / "processed" / "wikivoyage_chunks.jsonl"
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"Exported {len(records)} chunks to {output_file}")


if __name__ == "__main__":
    main()
