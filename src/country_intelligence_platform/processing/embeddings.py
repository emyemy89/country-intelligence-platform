"""Generate and incrementally maintain Wikivoyage embeddings."""

import hashlib
import json
import math
import os
from pathlib import Path

from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
BATCH_SIZE = 128
ENCODE_BATCH_SIZE = 32


def get_chunk_id(record: dict) -> str:
    """Return a deterministic ID, including for older chunk records."""
    if record.get("chunk_id"):
        return record["chunk_id"]
    country_code = record["country_code"]
    chunk_index = int(record["chunk_index"])
    return f"{country_code}_{chunk_index:04d}"


def get_text_hash(text: str) -> str:
    """Calculate a hash to detect changes in chunk text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    """Load JSONL records."""
    if not path.exists():
        return []
    records = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if line.strip():
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError as error:
                    raise ValueError(
                        f"Invalid JSON in {path}, line {line_number}"
                    ) from error
    return records


def save_jsonl_atomic(records: list[dict], output_file: Path) -> None:
    """Write JSONL safely without leaving a partially written output."""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    temporary_file = output_file.with_suffix(output_file.suffix + ".tmp")
    with temporary_file.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")
        file.flush()
        os.fsync(file.fileno())
    os.replace(temporary_file, output_file)


def valid_existing_embedding(record: dict, model_name: str, dimensions: int,) -> bool:
    """Check whether an existing embedding can safely be reused."""
    embedding = record.get("embedding")
    if record.get("embedding_model") != model_name:
        return False
    if record.get("text_hash") != get_text_hash(record["text"]):
        return False
    if not isinstance(embedding, list) or len(embedding) != dimensions:
        return False
    if not all(
        isinstance(value, (int, float)) and math.isfinite(value)
        for value in embedding
    ):
        return False
    return record.get("embedding_normalized") is True


def generate_embeddings(input_file: Path, output_file: Path) -> None:
    """Generate only missing or changed embeddings and preserve progress."""
    # Load and identify all current chunks.
    records = load_jsonl(input_file)
    if not records:
        raise ValueError(f"No chunks found in {input_file}")
    seen_ids = set()
    for record in records:
        record["chunk_id"] = get_chunk_id(record)
        if not record.get("text", "").strip():
            raise ValueError(f"Empty text in chunk {record['chunk_id']}")
        if record["chunk_id"] in seen_ids:
            raise ValueError(f"Duplicate chunk ID: {record['chunk_id']}")
        seen_ids.add(record["chunk_id"])

    # Load previous embeddings.
    existing_records = load_jsonl(output_file)
    existing_by_id = {}
    for record in existing_records:
        chunk_id = get_chunk_id(record)
        if chunk_id in existing_by_id:
            raise ValueError(f"Duplicate existing embedding: {chunk_id}")
        existing_by_id[chunk_id] = record

    # Load the model and determine its output dimensions.
    model = SentenceTransformer(MODEL_NAME, token=os.getenv("HF_TOKEN"),)
    dimensions = model.get_sentence_embedding_dimension()

    # Reuse embeddings only when their text and model match.
    pending = []
    for record in records:
        record["text_hash"] = get_text_hash(record["text"])
        old_record = existing_by_id.get(record["chunk_id"])
        if old_record and valid_existing_embedding(
            old_record,
            MODEL_NAME,
            dimensions,
        ):
            record["embedding"] = old_record["embedding"]
            record["embedding_model"] = MODEL_NAME
            record["embedding_dimensions"] = dimensions
            record["embedding_normalized"] = True
        else:
            pending.append(record)

    print(f"Total chunks: {len(records)}")
    print(f"Existing embeddings reused: {len(records) - len(pending)}")
    print(f"Chunks requiring embeddings: {len(pending)}")

    # Generate embeddings in recoverable batches.
    for start in range(0, len(pending), BATCH_SIZE):
        batch = pending[start:start + BATCH_SIZE]
        embeddings = model.encode(
            [record["text"] for record in batch],
            batch_size=ENCODE_BATCH_SIZE,
            show_progress_bar=True,
            normalize_embeddings=True,
        )
        for record, embedding in zip(batch, embeddings):
            record["embedding"] = embedding.tolist()
            record["embedding_model"] = MODEL_NAME
            record["embedding_dimensions"] = dimensions
            record["embedding_normalized"] = True
        # Save after each batch, not just at the end.
        completed_records = [
            record for record in records
            if "embedding" in record
        ]
        save_jsonl_atomic(completed_records, output_file)
        print(f"Saved {len(completed_records)}/{len(records)} embeddings.")

    # Rebuild the final output from the current input dataset.
    # This removes obsolete chunks that no longer exist in the input.
    save_jsonl_atomic(records, output_file)

    print(f"Total embedded chunks: {len(records)}")
    print(f"Embedding dimensions: {dimensions}")
    print(f"Saved to: {output_file}")
