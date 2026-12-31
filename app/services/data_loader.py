"""Read-only CSV data loading for VoltEdge."""

from pathlib import Path

import pandas as pd

from app.config.settings import DATA_DIR, DATA_FILES, DATE_COLUMNS, REQUIRED_COLUMNS


def _clean_string_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip leading/trailing whitespace from object/string columns without altering NaNs."""
    out = df.copy()
    for col in out.select_dtypes(include=["object", "string"]).columns:
        out[col] = out[col].where(out[col].isna(), out[col].astype(str).str.strip())
    return out


def _parse_dates(df: pd.DataFrame, date_cols: tuple[str, ...]) -> pd.DataFrame:
    """Parse configured date columns while keeping invalid/missing entries as NaT."""
    out = df.copy()
    for col in date_cols:
        if col in out.columns:
            out[col] = pd.to_datetime(out[col], errors="coerce")
    return out


def load_table(table_name: str, data_dir: Path | None = None) -> pd.DataFrame:
    """Load and type-normalize a single VoltEdge CSV table.

    Parameters
    ----------
    table_name:
        Logical table key from ``DATA_FILES``.
    data_dir:
        Optional override directory containing the CSV files. Defaults to ``data/raw``.

    Returns
    -------
    pd.DataFrame
        Read-only copy of the CSV with whitespace stripped and dates parsed.
    """
    if table_name not in DATA_FILES:
        valid = ", ".join(sorted(DATA_FILES))
        raise ValueError(f"Unknown table '{table_name}'. Expected one of: {valid}.")

    base_dir = Path(data_dir) if data_dir is not None else DATA_DIR
    path = base_dir / DATA_FILES[table_name]
    if not path.is_file():
        raise FileNotFoundError(f"Required data file not found: {path}")

    df = pd.read_csv(path, keep_default_na=True)
    missing_cols = [c for c in REQUIRED_COLUMNS[table_name] if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Table '{table_name}' is missing required columns: {missing_cols}")

    df = _clean_string_columns(df)
    df = _parse_dates(df, DATE_COLUMNS[table_name])
    return df


def load_all_tables(data_dir: Path | None = None) -> dict[str, pd.DataFrame]:
    """Load all six core VoltEdge CSV tables as a keyed dictionary."""
    return {name: load_table(name, data_dir=data_dir) for name in DATA_FILES}
