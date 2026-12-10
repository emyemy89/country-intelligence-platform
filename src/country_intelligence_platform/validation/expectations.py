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
