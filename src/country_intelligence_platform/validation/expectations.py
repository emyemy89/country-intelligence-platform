"""Great Expectations checks for processed project datasets."""

import great_expectations as gx
import pandas as pd


def _run_validation(dataframe: pd.DataFrame, dataset_name: str, expectations: list,
) -> dict:
    """Run a list of Great Expectations checks on a Pandas DataFrame."""

    # Create an isolated GX context and connect the DataFrame.
    context = gx.get_context(mode="ephemeral")
    data_source = context.data_sources.add_pandas(name=f"{dataset_name}_source")
    data_asset = data_source.add_dataframe_asset(name=dataset_name)

    batch_definition = data_asset.add_batch_definition_whole_dataframe(
        f"{dataset_name}_batch"
    )
    batch = batch_definition.get_batch(batch_parameters={"dataframe": dataframe})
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


def validate_countries(countries: pd.DataFrame) -> dict:
    """Validate processed country data."""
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
            column="population", min_value=0
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="area", min_value=0
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="latitude", min_value=-90, max_value=90
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="longitude", min_value=-180, max_value=180
        ),
    ]
    return _run_validation(countries, "countries", expectations)


def validate_weather(weather: pd.DataFrame) -> dict:
    """Validate processed weather data."""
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
            column_list=["country_code", "month"]
        ),
    ]
    return _run_validation(weather, "weather", expectations)


def validate_advisories(advisories: pd.DataFrame) -> dict:
    """Validate processed travel advisory data."""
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
        gx.expectations.ExpectCompoundColumnsToBeUnique(
            column_list=["country_code", "country_name"]
        ),
    ]
    return _run_validation(advisories, "advisories", expectations)


def validate_price_levels(price_levels: pd.DataFrame) -> dict:
    """Validate processed World Bank price-level data."""
    expectations = [
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="country_code"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="country_name"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="year"
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="year", min_value=2015, max_value=2025
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="price_level_index"
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="price_level_index", min_value=0, strict_min=True
        ),
        gx.expectations.ExpectCompoundColumnsToBeUnique(
            column_list=["country_code", "year"]
        ),
    ]
    return _run_validation(price_levels, "price_levels", expectations)


def validate_big_mac_index(big_mac: pd.DataFrame) -> dict:
    """Validate processed Big Mac Index data"""
    expectations = [
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="iso_a3"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="name"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="date"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="currency_code"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="local_price"
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="local_price", min_value=0, strict_min=True
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="dollar_ex"
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="dollar_ex", min_value=0, strict_min=True
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="dollar_price"
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="dollar_price", min_value=0, strict_min=True
        ),
        gx.expectations.ExpectCompoundColumnsToBeUnique(
            column_list=["iso_a3", "date"]
        ),
    ]
    return _run_validation(big_mac, "big_mac", expectations)

