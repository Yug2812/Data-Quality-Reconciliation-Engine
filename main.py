import argparse
import yaml

from src.ingestion.loader import load_csv
from src.validation.quality_checks import run_quality_checks
from src.reconciliation.engine import reconcile_datasets
from src.duplicate_detection.detector import find_duplicate_records
from src.reporting.report_generator import generate_report


def main():
    parser = argparse.ArgumentParser(
        description="Data Quality and Reconciliation Engine"
    )

    parser.add_argument("--source", default="data/sample/source.csv")
    parser.add_argument("--target", default="data/sample/target.csv")
    parser.add_argument("--key", default=None)
    parser.add_argument("--output", default="reports/reconciliation.json")

    args = parser.parse_args()

    with open("config/config.yaml", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}

    source = load_csv(args.source)
    target = load_csv(args.target)

    key = args.key or config["reconciliation"]["primary_key"]

    quality_report = {
        "source": run_quality_checks(source),
        "target": run_quality_checks(target)
    }

    duplicates = {
        "source": len(find_duplicate_records(source)),
        "target": len(find_duplicate_records(target))
    }

    reconciliation = reconcile_datasets(
        source,
        target,
        key=key,
        amount_column=config["reconciliation"]["amount_column"],
        tolerance=config["reconciliation"]["amount_tolerance"]
    )

    report = {
        "quality_checks": quality_report,
        "duplicate_summary": duplicates,
        "reconciliation": reconciliation
    }

    output = generate_report(report, args.output)

    print("Data Quality and Reconciliation completed.")
    print(f"Source records: {len(source)}")
    print(f"Target records: {len(target)}")
    print(f"Report generated: {output}")


if __name__ == "__main__":
    main()
