def find_duplicate_records(df, columns=None):
    if columns:
        missing = set(columns) - set(df.columns)

        if missing:
            raise ValueError(
                f"Columns not found: {sorted(missing)}"
            )

    return df[df.duplicated(subset=columns, keep=False)].copy()
