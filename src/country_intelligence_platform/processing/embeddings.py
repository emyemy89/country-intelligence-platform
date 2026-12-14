"""Generate embeddings for Wikivoyage text chunks."""

import os
from dotenv import load_dotenv
import json
from pathlib import Path
from sentence_transformers import SentenceTransformer

load_dotenv()
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"



def generate_embeddings(input_file: Path, output_file: Path,) -> None:
    model = SentenceTransformer(MODEL_NAME, token=os.getenv("HF_TOKEN"))
    with input_file.open("r", encoding="utf-8") as file:
        records = [json.loads(line) for line in file if line.strip()]
    texts = [record["text"] for record in records]
    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,
    )
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as file:
        for record, embedding in zip(records, embeddings):
            record["embedding"] = embedding.tolist()
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"Generated {len(embeddings)} embeddings.")
    print(f"Embedding dimensions: {embeddings.shape[1]}")
    print(f"Saved to: {output_file}")