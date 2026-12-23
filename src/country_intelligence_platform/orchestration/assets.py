"""Dagster assets for the country intelligence ingestion pipeline."""

from pathlib import Path

import dagster as dg
import pandas as pd

from country_intelligence_platform.ingestion.rest_countries import fetch_countries
from country_intelligence_platform.ingestion.open_meteo import fetch_weather
from country_intelligence_platform.ingestion.travel_advisories import fetch_travel_advisories
from country_intelligence_platform.ingestion.world_bank import fetch_price_levels
from country_intelligence_platform.ingestion.big_mac import fetch_big_mac_index

from country_intelligence_platform.processing.countries import process_countries
from country_intelligence_platform.processing.countries import process_advisories
from country_intelligence_platform.processing.weather import process_weather
from country_intelligence_platform.processing.world_bank import process_price_levels
from country_intelligence_platform.processing.big_mac import process_big_mac_index
from country_intelligence_platform.processing.embeddings import generate_embeddings

from country_intelligence_platform.validation.expectations import (
    validate_countries,
    validate_weather,
    validate_advisories,
    validate_price_levels,
    validate_big_mac_index,
)


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[3]


def save_raw_data(
    dataframe: pd.DataFrame,
    filename: str,
) -> dg.MaterializeResult:
    output_file = get_project_root() / "data" / "raw" / filename
    output_file.parent.mkdir(parents=True, exist_ok=True)
    dataframe.to_csv(output_file, index=False)

    return dg.MaterializeResult(
        metadata={
            "rows": len(dataframe),
            "output_file": str(output_file),
        }
    )


@dg.asset
def countries_raw() -> dg.MaterializeResult:
    """Fetch and save country metadata."""
    countries = fetch_countries()
    result = save_raw_data(countries, "countries.csv")

    return dg.MaterializeResult(
        metadata={
            "rows": len(countries),
            "unique_countries": int(countries["country_code"].nunique()),
            "output_file": result.metadata["output_file"],
        }
    )


@dg.asset(deps=[countries_raw])
def weather_raw() -> dg.MaterializeResult:
    """Fetch monthly weather data for countries with capital coordinates."""
    raw_dir = get_project_root() / "data" / "raw"
    countries_file = raw_dir / "countries.csv"
    output_file = raw_dir / "country_weather.csv"
    countries = pd.read_csv(countries_file)
    countries = countries.dropna(subset=["country_code"])
    # Resume from countries already saved in a previous run.
    if output_file.exists():
        existing = pd.read_csv(output_file)
        completed = set(existing["country_code"].dropna().astype(str))
    else:
        existing = pd.DataFrame()
        completed = set()

    for _, country in countries.iterrows():
        country_code = str(country["country_code"])

        if country_code in completed:
            continue
        latitude = country["latitude"]
        longitude = country["longitude"]
        if pd.isna(latitude) or pd.isna(longitude):
            continue

        weather = fetch_weather(float(latitude), float(longitude))
        if weather.empty:
            continue

        weather["country_code"] = country_code
        weather["country_name"] = country["name"]
        # Save after each country so completed work survives interruptions.
        existing = pd.concat([existing, weather], ignore_index=True)
        existing.to_csv(output_file, index=False)

        completed.add(country_code)
    final_data = pd.read_csv(output_file) if output_file.exists() else pd.DataFrame()

    return dg.MaterializeResult(
        metadata={
            "rows": len(final_data),
            "countries": int(final_data["country_code"].nunique())
            if not final_data.empty else 0,
            "output_file": str(output_file),
        }
    )

@dg.asset
def country_advisories_raw() -> dg.MaterializeResult:
    """Fetch and save country travel advisory data."""
    advisories = fetch_travel_advisories()
    return save_raw_data(advisories,"travel_advisories.csv",)


@dg.asset
def world_bank_raw() -> dg.MaterializeResult:
    """Fetch World Bank price-level data."""
    data = fetch_price_levels(start_year=2015, end_year=2025)
    return save_raw_data(data, "world_bank_price_levels.csv")


@dg.asset
def big_mac_raw() -> dg.MaterializeResult:
    """Fetch the Economist Big Mac Index dataset."""
    data = fetch_big_mac_index()
    return save_raw_data(data, "big_mac_index.csv")




### PROCESSED

@dg.asset(deps=[countries_raw])
def countries_processed() -> dg.MaterializeResult:
    """Clean and standardize raw country metadata."""
    project_root = get_project_root()
    raw_file = project_root / "data" / "raw" / "countries.csv"
    output_file = (project_root / "data" / "processed" / "countries_processed.csv")
    countries = pd.read_csv(raw_file)
    processed = process_countries(countries)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    processed.to_csv(output_file, index=False)

    return dg.MaterializeResult(
        metadata={
            "rows": len(processed),
            "unique_country_codes": int(processed["country_code"].nunique()),
            "missing_country_codes": int(processed["country_code"].isna().sum()),
            "output_file": str(output_file),
        }
    )


@dg.asset(deps=[country_advisories_raw, countries_processed])
def advisories_processed() -> dg.MaterializeResult:
    """Map travel advisories to ISO-3 country codes."""
    project_root = get_project_root()
    raw_dir = project_root / "data" / "raw"
    processed_dir = project_root / "data" / "processed"
    advisories = pd.read_csv(raw_dir / "travel_advisories.csv")
    countries = pd.read_csv(processed_dir / "countries_processed.csv")
    processed = process_advisories(advisories, countries)
    output_file = processed_dir / "advisories_processed.csv"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    processed.to_csv(output_file, index=False)

    return dg.MaterializeResult(
        metadata={
            "rows": len(processed),
            "matched_records": int(processed["country_code"].notna().sum()),
            "unmatched_records": int(processed["country_code"].isna().sum()),
            "output_file": str(output_file),
        }
    )


@dg.asset(deps=[weather_raw, countries_processed])
def weather_processed() -> dg.MaterializeResult:
    project_root = get_project_root()
    raw_file = project_root / "data" / "raw" / "country_weather.csv"
    processed_dir = project_root / "data" / "processed"
    output_file = processed_dir / "weather_processed.csv"
    weather = pd.read_csv(raw_file)
    processed = process_weather(weather)
    processed_dir.mkdir(parents=True, exist_ok=True)
    processed.to_csv(output_file, index=False)
    return dg.MaterializeResult(
        metadata={
            "rows": len(processed),
            "countries": int(processed["country_name"].nunique()),
            "missing_country_codes": int(
                processed["country_code"].isna().sum()
            ),
            "output_file": str(output_file),
        }
    )


@dg.asset(deps=[world_bank_raw, countries_processed])
def world_bank_processed() -> dg.MaterializeResult:
    project_root = get_project_root()
    raw_file = (project_root / "data" / "raw" / "world_bank_price_levels.csv")
    processed_dir = project_root / "data" / "processed"
    output_file = processed_dir / "world_bank_processed.csv"

    price_levels = pd.read_csv(raw_file)
    processed = process_price_levels(price_levels)

    processed_dir.mkdir(parents=True, exist_ok=True)
    processed.to_csv(output_file, index=False)

    return dg.MaterializeResult(
        metadata={
            "rows": len(processed),
            "countries": int(processed["country_code"].nunique()),
            "year_min": int(processed["year"].min()),
            "year_max": int(processed["year"].max()),
            "output_file": str(output_file),
        }
    )


@dg.asset(deps=[big_mac_raw, countries_processed])
def big_mac_processed() -> dg.MaterializeResult:
    project_root = get_project_root()
    raw_file = (project_root / "data" / "raw" / "big_mac_index.csv")
    processed_dir = project_root / "data" / "processed"
    output_file = processed_dir / "big_mac_processed.csv"

    big_mac = pd.read_csv(raw_file)
    processed = process_big_mac_index(big_mac)

    processed_dir.mkdir(parents=True, exist_ok=True)
    processed.to_csv(output_file, index=False)

    return dg.MaterializeResult(
        metadata={
            "rows": len(processed),
            "markets": int(processed["iso_a3"].nunique()),
            "date_min": str(processed["date"].min().date()),
            "date_max": str(processed["date"].max().date()),
            "output_file": str(output_file),
        }
    )



### VALIDATE
# The general validation function
def validate_processed_dataset(filename: str, validator, dataset_name: str,)\
-> dg.MaterializeResult:
    """Run Great Expectations validation on a processed dataset."""
    input_file = get_project_root() / "data" / "processed" / filename
    dataframe = pd.read_csv(input_file)
    report = validator(dataframe)
    metadata = {
        "dataset": dataset_name,
        "rows": len(dataframe),
        "successful_expectations": report["successful_expectations"],
        "total_expectations": report["total_expectations"],
    }
    if not report["success"]:
        failed_expectations = [
            result["expectation"]
            for result in report["results"]
            if not result["success"]
        ]
        raise dg.Failure(
            description=(
                f"Validation failed for {dataset_name}: "
                f"{failed_expectations}"
            ),
            metadata=metadata,
        )
    return dg.MaterializeResult(metadata=metadata)

@dg.asset(deps=[countries_processed])
def countries_validated() -> dg.MaterializeResult:
    return validate_processed_dataset(
        "countries_processed.csv",
        validate_countries,
        "countries",
    )


@dg.asset(deps=[weather_processed])
def weather_validated() -> dg.MaterializeResult:
    return validate_processed_dataset(
        "weather_processed.csv",
        validate_weather,
        "weather",
    )


@dg.asset(deps=[advisories_processed])
def advisories_validated() -> dg.MaterializeResult:
    return validate_processed_dataset(
        "advisories_processed.csv",
        validate_advisories,
        "advisories",
    )


@dg.asset(deps=[world_bank_processed])
def world_bank_validated() -> dg.MaterializeResult:
    return validate_processed_dataset(
        "world_bank_processed.csv",
        validate_price_levels,
        "world_bank",
    )


@dg.asset(deps=[big_mac_processed])
def big_mac_validated() -> dg.MaterializeResult:
    return validate_processed_dataset(
        "big_mac_processed.csv",
        validate_big_mac_index,
        "big_mac",
    )


@dg.asset
def wikivoyage_embeddings_generated() -> dg.MaterializeResult:
    """Generate embeddings for processed Wikivoyage chunks."""

    project_root = get_project_root()
    input_file = (project_root/ "data"/ "processed"/ "wikivoyage"/ "wikivoyage_chunks.jsonl")
    output_file = (project_root/ "data"/ "processed"/ "wikivoyage"/ "wikivoyage_embeddings.jsonl")

    if not input_file.exists():
        raise dg.Failure(description=f"Wikivoyage chunks file not found: {input_file}")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    generate_embeddings(input_file, output_file)
    with output_file.open(encoding="utf-8") as file:
        rows = sum(1 for line in file if line.strip())
    return dg.MaterializeResult(
        metadata={
            "rows": rows,
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
            "embedding_dimensions": 384,
            "output_file": str(output_file),
        }
    )



