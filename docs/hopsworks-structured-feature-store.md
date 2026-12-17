# Hopsworks integration in this PR

This PR publishes five validated structured CSV datasets to offline Hopsworks Feature Groups and defines two Feature Views. Dagster runs each upload only after its matching Great Expectations validation succeeds.

## What this PR adds

| Feature Group | Processed CSV | Primary key |
| --- | --- | --- |
| `country_profiles` | `countries_processed.csv` | `country_code` |
| `country_climate` | `weather_processed.csv` | `country_code`, `month` |
| `travel_advisories` | `advisories_processed.csv` | `country_code`, `country_name` |
| `world_bank_price_levels` | `world_bank_processed.csv` | `country_code`, `year` |
| `big_mac_index` | `big_mac_processed.csv` | `iso_a3`, `date` |

The views are `country_climate_fv` (country profiles joined to monthly climate) and `travel_advisories_fv` (advisory rows at their original grain). They are saved query definitions; they do not copy the CSV data.

The shared upload helper rejects missing or duplicate key values and waits for Hopsworks to finish each write before Dagster marks the asset successful. Repeated writes use keyed upserts. If a later CSV omits an old key, this implementation does not delete that old row.

All Hopsworks uploads and view creation use Dagster's `hopsworks` concurrency pool. The pool limit must be one so Hopsworks operations do not overlap. Other pipeline work can still run concurrently.

## Team setup and run

Each teammate should clone/pull the branch, install its locked dependencies, and provide their own Hopsworks credentials through `.env` or environment variables:

```bash
uv sync
```

Required variables:

```dotenv
HOPSWORKS_PROJECT=your_project_name
HOPSWORKS_API_KEY=your_api_key
```

From the repository root, start Dagster with the same command on Windows, macOS, and Linux:

```bash
uv run python scripts/run_dagster.py
```

The Python script uses a persistent per-user Dagster instance, sets the `hopsworks` pool limit to one, and starts the Dagster UI. It reapplies the same pool limit at startup, so teammates do not need a separate setup command. To use a different persistent instance location, set `DAGSTER_HOME` before running the script.

In Dagster, materialize the validated assets and their upload assets. Include `structured_feature_views_created` to create the two views after profile, climate, and advisory uploads succeed. Confirm successful runs in Dagster and check the groups and views in the Hopsworks project.

## Files changed

- `hopsworks/` contains the connection, shared Feature Group writer, and two view definitions.
- `orchestration/hopsworks_assets.py` defines five uploads and the view creation asset; `definitions.py` registers them.
- `orchestration/assets.py` adds the missing country raw-data dependency.
- `validation/expectations.py` checks the climate and advisory composite keys.
- `pyproject.toml` and `uv.lock` select the Hopsworks 5.2 client and compatible `httpx` version.
- `scripts/run_dagster.py` applies the local pool limit and starts Dagster across operating systems.
