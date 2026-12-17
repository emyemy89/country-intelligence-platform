"""Structured proof-of-concept Feature View definitions."""


def create_structured_feature_views(feature_store):
    """Create stable version-1 views over uploaded structured Feature Groups."""
    profiles = feature_store.get_feature_group(name="country_profiles", version=1)
    climate = feature_store.get_feature_group(name="country_climate", version=1)
    advisories = feature_store.get_feature_group(name="travel_advisories", version=1)

    climate_query = profiles.select_all().join(climate.select_all(), on=["country_code"])
    feature_store.get_or_create_feature_view(
        name="country_climate_fv", version=1, query=climate_query
    )
    feature_store.get_or_create_feature_view(
        name="travel_advisories_fv", version=1, query=advisories.select_all()
    )
