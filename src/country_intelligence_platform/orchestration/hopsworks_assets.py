"""Dagster assets that publish validated structured data to Hopsworks."""
import json
import pandas as pd
import dagster as dg

from country_intelligence_platform.hopsworks.client import get_feature_store
from country_intelligence_platform.hopsworks.feature_groups import write_feature_group
from country_intelligence_platform.hopsworks.feature_views import create_structured_feature_views
from country_intelligence_platform.hopsworks.vector_indexes import upload_wikivoyage_embeddings
from country_intelligence_platform.orchestration.assets import get_project_root


def _upload(filename: str, name: str, primary_key: list[str]) -> dg.MaterializeResult:
    dataframe = pd.read_csv(get_project_root() / "data" / "processed" / filename)
    if name == "big_mac_index":
        dataframe["date"] = pd.to_datetime(dataframe["date"]).dt.date
    result = write_feature_group(
        get_feature_store(), dataframe, name=name, primary_key=primary_key
    )
    return dg.MaterializeResult(metadata=result)


@dg.asset(deps=["countries_validated"], pool="hopsworks")
def country_profiles_uploaded() -> dg.MaterializeResult:
    return _upload("countries_processed.csv", "country_profiles", ["country_code"])


# Assign Hopsworks operations to one Dagster concurrency pool so the instance
# can serialize them without adding false data dependencies between datasets.
@dg.asset(deps=["weather_validated"], pool="hopsworks")
def country_climate_uploaded() -> dg.MaterializeResult:
    return _upload("weather_processed.csv", "country_climate", ["country_code", "month"])


@dg.asset(deps=["advisories_validated"], pool="hopsworks")
def travel_advisories_uploaded() -> dg.MaterializeResult:
    return _upload("advisories_processed.csv", "travel_advisories", ["country_code", "country_name"])


@dg.asset(deps=["world_bank_validated"], pool="hopsworks")
def world_bank_price_levels_uploaded() -> dg.MaterializeResult:
    return _upload("world_bank_processed.csv", "world_bank_price_levels", ["country_code", "year"])


@dg.asset(deps=["big_mac_validated"], pool="hopsworks")
def big_mac_index_uploaded() -> dg.MaterializeResult:
    return _upload("big_mac_processed.csv", "big_mac_index", ["iso_a3", "date"])


@dg.asset(
    deps=[country_profiles_uploaded, country_climate_uploaded, travel_advisories_uploaded],
    pool="hopsworks",
)
def structured_feature_views_created() -> dg.MaterializeResult:
    create_structured_feature_views(get_feature_store())
    return dg.MaterializeResult(metadata={"feature_views": ["country_climate_fv", "travel_advisories_fv"], "version": 1})


@dg.asset(
    deps=["wikivoyage_embeddings_generated"],
    pool="hopsworks",
)
def wikivoyage_embeddings_uploaded():
    """Upload Wikivoyage embeddings to Hopsworks."""

    root = get_project_root()

    input_file = (
        root
        / "data"
        / "processed"
        / "wikivoyage"
        / "wikivoyage_embeddings.jsonl"
    )

    records = []

    with input_file.open(encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    dataframe = pd.DataFrame(records)

    return upload_wikivoyage_embeddings(
        get_feature_store(),
        dataframe,
    )
