"""Dagster definitions for the country intelligence project.
Use it with command:
uv run dagster dev -m country_intelligence_platform.orchestration.definitions
"""

import dagster as dg

from country_intelligence_platform.orchestration.assets import (
    countries_raw, weather_raw,
    country_advisories_raw, world_bank_raw, big_mac_raw,
    countries_processed, advisories_processed, weather_processed,
    world_bank_processed, big_mac_processed,
)

defs = dg.Definitions(
    assets=[
        countries_raw, weather_raw,
        country_advisories_raw, world_bank_raw, big_mac_raw,
        countries_processed, advisories_processed, weather_processed,
        world_bank_processed, big_mac_processed,
    ])