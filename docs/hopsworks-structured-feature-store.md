# Hopsworks structured data guide

This guide explains the structured data integration in everyday language. It is for a reader who has not used Hopsworks or Dagster before.

## The short version

This repository collects country information from several sources, cleans it into CSV files, and checks that the cleaned files look reliable. The new integration adds Dagster steps that send those checked files to Hopsworks.

Hopsworks is an online service that can store organized data for analytics and machine learning. In this project, it stores five tables called **Feature Groups**. It also stores two saved queries called **Feature Views**. A Feature View describes how to read or combine Feature Groups; it is not another uploaded copy of the CSV data.

Dagster is the workflow runner. It shows the steps and their order, and it runs a step only after its required earlier steps have succeeded. In this integration, Dagster is responsible for both checking the data and sending it to Hopsworks.

## The path data takes

The data follows this sequence:

1. The existing pipeline fetches source data and saves raw CSV files under `data/raw/`.
2. Processing code cleans and standardizes those files, then writes processed CSV files under `data/processed/`.
3. Great Expectations checks the processed files. It checks such things as required values, valid ranges, and uniqueness of the row keys.
4. A Hopsworks upload asset reads the matching processed CSV and writes it to its Feature Group.
5. After the relevant groups have been uploaded, a final Dagster asset saves the two Feature View definitions in Hopsworks.

The upload steps depend on validation. That ordering matters: if a validation step fails, its corresponding upload step must not run.

```text
countries_processed → countries_validated → country_profiles_uploaded ─┐
weather_processed   → weather_validated   → country_climate_uploaded ───┤
advisories_processed→ advisories_validated→ travel_advisories_uploaded ─┼→ structured_feature_views_created
world_bank_processed→ world_bank_validated→ world_bank_price_levels_uploaded
big_mac_processed   → big_mac_validated   → big_mac_index_uploaded
```

The country processing asset also now depends on `countries_raw`, so Dagster knows the raw country file must exist before processing it.

## What is a Feature Group?

A Feature Group is a named table in Hopsworks. Think of it as a structured spreadsheet in a shared data platform: it has named columns and rows, and its primary key tells Hopsworks how to identify each row.

The integration creates or retrieves each group at version 1. These groups are configured for offline storage only. That is suitable for this proof of concept, where the purpose is to store and explore structured data rather than serve low-latency values to a live application.

| Hopsworks Feature Group | Processed CSV | What one row represents | Primary key |
| --- | --- | --- | --- |
| `country_profiles` | `countries_processed.csv` | One country profile | `country_code` |
| `country_climate` | `weather_processed.csv` | One country in one calendar month | `country_code`, `month` |
| `travel_advisories` | `advisories_processed.csv` | One advisory row for a country | `country_code`, `country_name` |
| `world_bank_price_levels` | `world_bank_processed.csv` | One country in one year | `country_code`, `year` |
| `big_mac_index` | `big_mac_processed.csv` | One market on one observation date | `iso_a3`, `date` |

The different historical datasets stay in separate groups because they have different time grains. The weather table has a month but no real event timestamp, so the integration does not invent an `updated_at` or event-time field. The Big Mac `date` column is converted to date values before upload.

## What is a Feature View?

A Feature View is a saved recipe for reading data from one or more Feature Groups. It records a query so later users can read those features consistently. It does not duplicate or upload the CSV rows a second time.

This proof of concept defines two views, both at version 1:

### `country_climate_fv`

This view joins `country_profiles` with `country_climate` on `country_code`. The climate `month` remains in the result. A country can therefore still have one output row for each of its months; it is not reduced to one yearly or country-level climate record.

### `travel_advisories_fv`

This view selects the rows from `travel_advisories` directly. It preserves the advisory row grain. Advisories are not joined into the climate view because multiple advisory records can exist for the same country.

The view definitions are in `src/country_intelligence_platform/hopsworks/feature_views.py`.

## Why are Feature Groups in Dagster?

It is possible to create a Feature Group directly from a Python script or notebook. That is useful for a one-time experiment, and it is why an earlier AI-assisted attempt could create groups without Dagster. Creating a group that way is a separate manual action: it does not automatically prove that the repository's current files passed its validations, and it does not give the project a recorded workflow step to repeat the upload.

Putting uploads in Dagster makes the data handoff visible and repeatable. In the Dagster graph, each upload has its own node and a connection from its matching validation node. The same run therefore communicates which checked CSV was sent to which Hopsworks group. Dagster can stop an upload if its matching validation fails, and it can record metadata such as rows uploaded, group name, and version.

Dagster does not make Hopsworks more capable, and a direct script can still be appropriate for a one-off experiment. For the recurring project pipeline, the graph is a better home for the uploads because it records their prerequisites and outcome. This integration does not enable any recurring schedule. Agree on each source's refresh frequency and confirm repeat runs before scheduling it.

## How repeat uploads work

Before writing, the shared upload helper checks that all key columns exist, that no key value is missing, and that the full key combination is unique within the CSV. This prevents an ambiguous input file from being written.

The helper asks Hopsworks for the version 1 Feature Group, creating it if needed, and calls the Feature Group insert API. The installed Hopsworks API defaults that call to `operation="upsert"`; with the configured primary keys, rows with matching keys are updated and new keys are added. This makes a repeat upload of the same snapshot safe from simply appending duplicate versions of the same keys. Hopsworks documents this key-based behavior for offline feature groups using a time-travel table format such as Delta.

This is a full snapshot write pattern using upsert, not a delete-and-replace operation. If a later CSV omits a key that existed in an earlier upload, this code does not delete that older row. If source data can remove records, the project should define and implement a deletion or snapshot replacement policy before relying on scheduled refreshes.

## Files changed for the integration

- `src/country_intelligence_platform/hopsworks/client.py` reads `HOPSWORKS_API_KEY` and `HOPSWORKS_PROJECT` and opens the Hopsworks connection. It does not put credentials in Dagster metadata.
- `src/country_intelligence_platform/hopsworks/feature_groups.py` contains the shared key checks and upload logic for all five structured datasets.
- `src/country_intelligence_platform/hopsworks/feature_views.py` defines the climate and advisory view queries.
- `src/country_intelligence_platform/orchestration/hopsworks_assets.py` defines five upload assets and the feature-view asset.
- `src/country_intelligence_platform/orchestration/definitions.py` registers these assets so Dagster can display and run them.
- `src/country_intelligence_platform/orchestration/assets.py` adds the missing dependency from `countries_processed` to `countries_raw`.
- `src/country_intelligence_platform/validation/expectations.py` checks weather key uniqueness using country code plus month and advisory key uniqueness using country code plus country name.

## Credentials and connection setup

The machine that runs Dagster needs a `.env` file or environment variables containing:

```dotenv
HOPSWORKS_PROJECT=your_hopsworks_project_name
HOPSWORKS_API_KEY=your_hopsworks_api_key
```

Keep the real API key private. Do not commit it, paste it into source code, or include it in screenshots or logs. The repository's `.env` file is ignored by Git; confirm that before pushing.

The configured project name and key must belong together, and that account must have permission to create Feature Groups and Feature Views in that Hopsworks project.

## How to run it

From the repository root, start Dagster:

```bash
uv run dagster dev -m country_intelligence_platform.orchestration.definitions
```

Open the Dagster UI shown by the command. In the asset graph, select the validated assets and their downstream upload assets. To publish all five datasets, materialize each validated asset and corresponding upload asset. To create both views as well, include `structured_feature_views_created`; it will wait for country profiles, climate, and advisory uploads.

For a first Hopsworks run, the selected materialization should include the upstream raw and processed assets if those assets have not already been materialized in that Dagster instance. If you only select an upload asset, Dagster requires its validated parent to have a successful materialization available.

After the run completes successfully, inspect the Hopsworks project's Feature Store or Catalog. Look for the five Feature Groups listed above and the two Feature Views. A node appearing in Dagster's graph means code has defined that step; a successful materialization means the step ran. Check the run result and Hopsworks project before concluding that remote objects exist.

## What was checked in this branch

Local verification confirmed that Dagster can load all five upload assets and the view asset. The installed Hopsworks client exposes the group creation, insert, and view creation methods called by the code. Each current processed CSV passed its Great Expectations validator; each requested primary key had zero missing rows and zero duplicate rows in the local processed data.

Those checks do not connect to Hopsworks or create remote objects. The first remote materialization still needs to run with working credentials, network access, and permissions. Once that succeeds, confirm the groups and views in the Hopsworks UI. Do not enable a recurring schedule until the team has agreed source refresh frequencies and decided how removed source rows should be handled.
