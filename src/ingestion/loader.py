from pathlib import Path
import pandas as pd


def load_csv(file_path):
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    return pd.read_csv(path)
