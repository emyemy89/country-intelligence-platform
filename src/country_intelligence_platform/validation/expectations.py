"""Great Expectations checks for processed country data."""

import great_expectations as gx
import pandas as pd


def validate_countries(countries: pd.DataFrame) -> dict:
    """Validate processed country data using Great Expectations."""
    # Create an isolated GX context
    context = gx.get_context(mode="ephemeral")

    # Connect the Pandas df to GX
    data_source = context.data_sources.add_pandas(name="countries_source")
    data_asset = data_source.add_dataframe_asset(name="countries")

    batch_definition = (
        data_asset.add_batch_definition_whole_dataframe("countries_batch")
    )

    batch = batch_definition.get_batch(batch_parameters={"dataframe": countries})

    # Define country data expectations.
    expectations = [
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="country_code"
        ),
        gx.expectations.ExpectColumnValuesToBeUnique(
            column="country_code"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="name"
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="population",
            min_value=0,
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="area",
            min_value=0,
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="latitude",
            min_value=-90,
            max_value=90,
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="longitude",
            min_value=-180,
            max_value=180,
        ),
    ]

    results = []
    for expectation in expectations:
        result = batch.validate(expectation)
        results.append({
            "expectation": expectation.expectation_type,
            "column": expectation.column,
            "success": result.success,
        })

    successful = sum(result["success"] for result in results)

    return {
        "success": successful == len(results),
        "successful_expectations": successful,
        "total_expectations": len(results),
        "results": results,
    }

def validate_weather(weather: pd.DataFrame) -> dict:
    context = gx.get_context(mode="ephemeral")
    data_source = context.data_sources.add_pandas(name="weather_source")
    data_asset = data_source.add_dataframe_asset(name="weather")
    batch_definition = data_asset.add_batch_definition_whole_dataframe(
        "weather_batch"
    )
    batch = batch_definition.get_batch(batch_parameters={"dataframe": weather})
    expectations = [
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="country_name"
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="month", min_value=1, max_value=12
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="avg_temperature", min_value=-90, max_value=60
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="min_temperature", min_value=-90, max_value=60
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="max_temperature", min_value=-90, max_value=60
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="precipitation", min_value=0
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="avg_humidity", min_value=0, max_value=100
        ),
        gx.expectations.ExpectCompoundColumnsToBeUnique(
            column_list=["country_name", "month"]
        ),
    ]

    results = []
    for expectation in expectations:
        result = batch.validate(expectation)
        results.append({
            "expectation": expectation.expectation_type,
            "column": getattr(expectation, "column", None),
            "success": result.success,
        })
    successful = sum(result["success"] for result in results)
    return {
        "success": successful == len(results),
        "successful_expectations": successful,
        "total_expectations": len(results),
        "results": results,
    }


def validate_advisories(advisories: pd.DataFrame) -> dict:
    """Validate processed travel advisory data using Great Expectations."""
    context = gx.get_context(mode="ephemeral")
    data_source = context.data_sources.add_pandas(name="advisories_source")
    data_asset = data_source.add_dataframe_asset(name="advisories")
    batch_definition = data_asset.add_batch_definition_whole_dataframe(
        "advisories_batch"
    )
    batch = batch_definition.get_batch(batch_parameters={"dataframe": advisories})

    expectations = [
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="country_name"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="country_code"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="advisory_level"
        ),
        gx.expectations.ExpectColumnValuesToBeInSet(
            column="advisory_level",
            value_set=[1, 2, 3, 4, 10, 20, 30],
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="advisory_label"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="advisory_url"
        ),
    ]

    results = []
    for expectation in expectations:
        result = batch.validate(expectation)
        results.append({
            "expectation": expectation.expectation_type,
            "column": getattr(expectation, "column", None),
            "success": result.success,
        })
    successful = sum(result["success"] for result in results)
    return {
        "success": successful == len(results),
        "successful_expectations": successful,
        "total_expectations": len(results),
        "results": results,
    }


def validate_price_levels(price_levels: pd.DataFrame) -> dict:
    """Validate processed World Bank price-level data."""
    context = gx.get_context(mode="ephemeral")
    data_source = context.data_sources.add_pandas(name="world_bank_source")
    data_asset = data_source.add_dataframe_asset(name="price_levels")
    batch_definition = data_asset.add_batch_definition_whole_dataframe(
        "price_levels_batch"
    )
    batch = batch_definition.get_batch(batch_parameters={"dataframe": price_levels})

    expectations = [
        gx.expectations.ExpectColumnValuesToNotBeNull(column="country_code"),
        gx.expectations.ExpectColumnValuesToNotBeNull(column="country_name"),
        gx.expectations.ExpectColumnValuesToNotBeNull(column="year"),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="year",
            min_value=2015,
            max_value=2025,
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="price_level_index"
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="price_level_index",
            min_value=0,
            strict_min=True,
        ),
        gx.expectations.ExpectCompoundColumnsToBeUnique(
            column_list=["country_code", "year"]
        ),
    ]

    results = []
    for expectation in expectations:
        result = batch.validate(expectation)
        results.append({
            "expectation": expectation.expectation_type,
            "column": getattr(expectation, "column", None),
            "success": result.success,
        })
    successful = sum(result["success"] for result in results)
    return {
        "success": successful == len(results),
        "successful_expectations": successful,
        "total_expectations": len(results),
        "results": results,
    }

