"""Shared, repeatable writers for structured Feature Groups."""

import pandas as pd


def write_feature_group(
    feature_store,
    dataframe: pd.DataFrame,
    *,
    name: str,
    primary_key: list[str],
) -> dict:
    """Upsert a validated DataFrame to an offline Delta Feature Group."""
    missing_columns = set(primary_key) - set(dataframe.columns)
    if missing_columns:
        raise ValueError(f"{name} is missing primary key columns: {sorted(missing_columns)}")
    if dataframe[primary_key].isna().any().any():
        raise ValueError(f"{name} contains null primary key values")
    if dataframe.duplicated(primary_key).any():
        raise ValueError(f"{name} contains duplicate primary key values")

    group = feature_store.get_or_create_feature_group(
        name=name,
        version=1,
        primary_key=primary_key,
        online_enabled=False,
        time_travel_format="DELTA",
    )
    # Non-Spark Hopsworks clients can return before the write job has finished.
    # Wait so Dagster only reports materialization after Hopsworks confirms the write.
    group.insert(dataframe, wait=True)
    return {"rows_uploaded": len(dataframe), "feature_group": name, "version": 1}
