import pandas as pd


def check_missing_values(df):
    return df.isnull().sum().to_dict()


def check_duplicates(df):
    return int(df.duplicated().sum())


def check_data_types(df, expected_schema=None):
    results = {}

    for column in df.columns:
        actual_type = str(df[column].dtype)

        expected_type = (
            expected_schema.get(column)
            if expected_schema else None
        )

        results[column] = {
            "actual": actual_type,
            "expected": expected_type,
            "valid": (
                expected_type is None
                or actual_type == expected_type
            )
        }

    return results


def run_quality_checks(df):
    return {
        "total_records": len(df),
        "total_columns": len(df.columns),
        "missing_values": check_missing_values(df),
        "duplicate_records": check_duplicates(df),
        "column_types": check_data_types(df)
    }
