"""CSV loading and saving utilities for TruthLens AI."""

from pathlib import Path
import pandas as pd


def read_csv(file_path):
    """
    Read a CSV dataset safely.

    Args:
        file_path: Path to the CSV file.

    Returns:
        pandas DataFrame.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    if path.suffix.lower() != ".csv":
        raise ValueError("Only CSV files are supported.")

    return pd.read_csv(path)


def write_csv(dataframe, file_path):
    """
    Save a DataFrame as a CSV file.

    Creates parent directories automatically.
    """
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame.")

    path = Path(file_path)

    if path.suffix.lower() != ".csv":
        raise ValueError("Output file must have a .csv extension.")

    path.parent.mkdir(parents=True, exist_ok=True)

    dataframe.to_csv(path, index=False)

    return path