from pathlib import Path
import pandas as pd
from country_intelligence_platform.validation.expectations import validate_price_levels


def main():
    project_root = Path(__file__).resolve().parents[2]
    input_file = (
        project_root / "data" / "processed" / "world_bank_processed.csv"
    )

    price_levels = pd.read_csv(input_file)
    report = validate_price_levels(price_levels)
    print("\nGreat Expectations World Bank validation results")
    print("------------------------------------------------")
    for result in report["results"]:
        status = "PASS" if result["success"] else "FAIL"
        print(f"{status}: {result['expectation']}")
    print(
        f"\nPassed: {report['successful_expectations']}"
        f"/{report['total_expectations']}"
    )
    print(f"Overall success: {report['success']}")
    if not report["success"]:
        raise RuntimeError("World Bank data validation failed.")

if __name__ == "__main__":
    main()
