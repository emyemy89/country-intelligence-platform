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


```bash
uv sync
```

```bash
uv run python scripts/run_dagster.py
```


## Files changed

- `hopsworks/` contains the connection, shared Feature Group writer, and two view definitions.
- `orchestration/hopsworks_assets.py` defines five uploads and the view creation asset; `definitions.py` registers them.
- `orchestration/assets.py` adds the missing country raw-data dependency.
- `validation/expectations.py` checks the climate and advisory composite keys.
- `pyproject.toml` and `uv.lock` select the Hopsworks 5.2 client and compatible `httpx` version.
- `scripts/run_dagster.py` applies the local pool limit and starts Dagster across operating systems.
