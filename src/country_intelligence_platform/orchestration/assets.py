
"""Dagster assets for the country intelligence pipeline."""

from pathlib import Path
import dagster as dg

from country_intelligence_platform.ingestion.rest_countries import fetch_countries


@dg.asset
def countries_raw() -> dg.MaterializeResult:
    """Fetch country metadata and save it to data/raw."""

    project_root = Path(__file__).resolve().parents[3]
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    countries = fetch_countries()

    output_file = raw_dir / "countries.csv"
    countries.to_csv(output_file, index=False)

    return dg.MaterializeResult(
        metadata={
            "rows": dg.MetadataValue.int(len(countries)),
            "countries": dg.MetadataValue.int(
                countries["country_code"].nunique()
            ),
            "output_file": dg.MetadataValue.path(str(output_file)),
        }
    )
