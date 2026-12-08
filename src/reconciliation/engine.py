import pandas as pd


def reconcile_datasets(
    source_df,
    target_df,
    key,
    compare_columns=None,
    amount_column=None,
    tolerance=0.01
):
    for name, df in [
        ("source", source_df),
        ("target", target_df)
    ]:
        if key not in df.columns:
            raise ValueError(
                f"Key '{key}' missing from {name} dataset"
            )

        if df[key].isna().any():
            raise ValueError(
                f"Null reconciliation keys found in {name} dataset"
            )

        if df[key].duplicated().any():
            raise ValueError(
                f"Duplicate reconciliation keys found in {name} dataset"
            )

    columns = compare_columns or [
        col for col in source_df.columns
        if col != key and col in target_df.columns
    ]

    if amount_column and amount_column not in columns:
        columns.append(amount_column)

    missing_columns = [
        col for col in columns
        if col not in source_df.columns
        or col not in target_df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Comparison columns missing: {missing_columns}"
        )

    merged = source_df.merge(
        target_df,
        on=key,
        how="outer",
        suffixes=("_source", "_target"),
        indicator=True
    )

    matched = merged[merged["_merge"] == "both"].copy()

    differences = []

    for _, row in matched.iterrows():
        record_differences = []

        for column in columns:
            source_value = row[f"{column}_source"]
            target_value = row[f"{column}_target"]

            if amount_column == column:
                if abs(float(source_value) - float(target_value)) > tolerance:
                    record_differences.append(column)
            elif pd.isna(source_value) and pd.isna(target_value):
                continue
            elif source_value != target_value:
                record_differences.append(column)

        if record_differences:
            differences.append({
                key: row[key],
                "mismatched_columns": record_differences
            })

    return {
        "source_count": len(source_df),
        "target_count": len(target_df),
        "matched_count": len(matched) - len(differences),
        "missing_in_target": merged.loc[
            merged["_merge"] == "left_only", key
        ].tolist(),
        "missing_in_source": merged.loc[
            merged["_merge"] == "right_only", key
        ].tolist(),
        "mismatches": differences
    }
