import json
from pathlib import Path

import pandas as pd

from country_intelligence_platform.hopsworks.client import (
    get_feature_store,
)
from country_intelligence_platform.hopsworks.vector_indexes import (
    upload_wikivoyage_embeddings,
)


def main():
    root = Path(__file__).resolve().parents[1]

    input_file = (
        root
        / "data"
        / "processed"
        / "wikivoyage"
        / "wikivoyage_embeddings.jsonl"
    )

    records = []

    with input_file.open(encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    dataframe = pd.DataFrame(records)

    result = upload_wikivoyage_embeddings(
        get_feature_store(),
        dataframe,
    )

    print(result)


if __name__ == "__main__":
    main()
