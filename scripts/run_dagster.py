"""Configure the local Dagster pool and start the project, on any OS."""

import os
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DAGSTER_HOME = Path.home() / ".dagster" / "country-intelligence-platform"


def main() -> None:
    dagster_home = Path(
        os.environ.get("DAGSTER_HOME", str(DEFAULT_DAGSTER_HOME))
    ).expanduser()
    dagster_home.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["DAGSTER_HOME"] = str(dagster_home)

    subprocess.run(
        ["uv", "run", "dagster", "instance", "concurrency", "set", "hopsworks", "1"],
        cwd=PROJECT_ROOT,
        env=env,
        check=True,
    )
    subprocess.run(
        ["uv", "run", "dagster", "dev", "-m", "country_intelligence_platform.orchestration.definitions"],
        cwd=PROJECT_ROOT,
        env=env,
        check=True,
    )


if __name__ == "__main__":
    main()
