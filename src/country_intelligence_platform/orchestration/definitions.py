"""Dagster definitions for the country intelligence project.
Use it with command:
uv run dagster dev -m country_intelligence_platform.orchestration.definitions
"""

import dagster as dg

from country_intelligence_platform.orchestration.assets import (
    # Raw
    countries_raw, weather_raw,
    country_advisories_raw, world_bank_raw, big_mac_raw,
    # Process
    countries_processed, advisories_processed, weather_processed,
    world_bank_processed, big_mac_processed,
    # Validate
    countries_validated, weather_validated,
    advisories_validated, world_bank_validated, big_mac_validated,
    # Embeddings
    wikivoyage_embeddings_generated,
)

from country_intelligence_platform.orchestration.hopsworks_assets import (
    country_profiles_uploaded,
    country_climate_uploaded,
    travel_advisories_uploaded,
    world_bank_price_levels_uploaded,
    big_mac_index_uploaded,
    structured_feature_views_created,
    wikivoyage_embeddings_uploaded,
)



defs = dg.Definitions(
    assets=[
        # Structured Data
        countries_raw, weather_raw,
        country_advisories_raw, world_bank_raw, big_mac_raw,
        countries_processed, weather_processed,
        advisories_processed, world_bank_processed, big_mac_processed,
        countries_validated, weather_validated,
        advisories_validated, world_bank_validated, big_mac_validated,
        # Wikivoyage embeddings
        wikivoyage_embeddings_generated,
        wikivoyage_embeddings_uploaded,
        # Hopsworks structured data
        country_profiles_uploaded,
        country_climate_uploaded,
        travel_advisories_uploaded,
        world_bank_price_levels_uploaded,
        big_mac_index_uploaded,
        structured_feature_views_created,
    ])