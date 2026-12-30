"""Create authenticated Hopsworks Feature Store connections."""

import os

import hopsworks
from dotenv import load_dotenv


def get_feature_store():
    """Connect using HOPSWORKS_API_KEY and HOPSWORKS_PROJECT from the environment."""
    load_dotenv()
    api_key = os.getenv("HOPSWORKS_API_KEY")
    project = os.getenv("HOPSWORKS_PROJECT")
    if not api_key or not project:
        raise RuntimeError(
            "Set HOPSWORKS_API_KEY and HOPSWORKS_PROJECT in the environment."
        )
    return hopsworks.login(api_key_value=api_key, project=project).get_feature_store()
