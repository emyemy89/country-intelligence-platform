"""Hopsworks Feature Group for Wikivoyage embeddings."""

import numpy as np
import pandas as pd
from hsfs import embedding


EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSIONS = 384
FEATURE_GROUP_NAME = "wikivoyage_embeddings"
FEATURE_GROUP_VERSION = 1


def validate_embeddings(dataframe: pd.DataFrame) -> None:
    """Validate Wikivoyage embedding records before uploading."""

    required_columns = [
        "chunk_id",
        "country_code",
        "text",
        "embedding",
        "embedding_model",
        "embedding_dimensions",
        "embedding_normalized",
    ]

    missing = set(required_columns) - set(dataframe.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if dataframe.empty:
        raise ValueError("No embeddings to upload.")

    if dataframe["chunk_id"].isna().any():
        raise ValueError("Null chunk IDs found.")

    if dataframe["chunk_id"].duplicated().any():
        raise ValueError("Duplicate chunk IDs found.")

    if dataframe["text"].isna().any():
        raise ValueError("Null text values found.")

    if not (dataframe["embedding_model"] == EMBEDDING_MODEL).all():
        raise ValueError("Unexpected embedding model.")

    if not (
        dataframe["embedding_dimensions"] == EMBEDDING_DIMENSIONS
    ).all():
        raise ValueError("Unexpected embedding dimensions.")

    for vector in dataframe["embedding"]:
        array = np.asarray(vector, dtype=np.float32)

        if array.shape != (EMBEDDING_DIMENSIONS,):
            raise ValueError("Invalid embedding dimensions.")

        if not np.isfinite(array).all():
            raise ValueError("Embedding contains invalid numerical values.")

    max_text_length = dataframe["text"].str.len().max()

    print(f"Records to upload: {len(dataframe)}")
    print(f"Maximum text length: {max_text_length}")


def get_wikivoyage_feature_group(feature_store):
    """Create or retrieve the Wikivoyage embedding Feature Group."""

    embedding_index = embedding.EmbeddingIndex(
        index_name=FEATURE_GROUP_NAME
    )

    embedding_index.add_embedding(
        name="embedding",
        dimension=EMBEDDING_DIMENSIONS,
        similarity_function_type=embedding.SimilarityFunctionType.COSINE,
    )

    return feature_store.get_or_create_feature_group(
        name=FEATURE_GROUP_NAME,
        version=FEATURE_GROUP_VERSION,
        description="Wikivoyage text chunks and embeddings for travel assistance",
        primary_key=["chunk_id"],
        online_enabled=True,
        embedding_index=embedding_index,
    )


def upload_wikivoyage_embeddings(feature_store, dataframe):
    """Validate and upload Wikivoyage embeddings."""
    validate_embeddings(dataframe)
    feature_group = get_wikivoyage_feature_group(feature_store)
    feature_group.insert(dataframe, wait=True)

    return {
        "rows_uploaded": len(dataframe),
        "feature_group": FEATURE_GROUP_NAME,
        "version": FEATURE_GROUP_VERSION,
    }
