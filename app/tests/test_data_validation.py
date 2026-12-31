"""Unit tests for data_loader and data_validation."""

import pandas as pd
import pytest

from app.services.data_loader import load_all_tables, load_table
from app.services.data_validation import validate_datasets


@pytest.fixture(scope="module")
def tables() -> dict[str, pd.DataFrame]:
    return load_all_tables()


def test_load_all_six_tables(tables: dict[str, pd.DataFrame]) -> None:
    assert set(tables.keys()) == {"products", "failure_modes", "sales", "units", "failures", "claims"}
    assert len(tables["units"]) == 41390
    assert len(tables["failures"]) == 1230
    assert len(tables["claims"]) == 934
    assert pd.api.types.is_datetime64_any_dtype(tables["units"]["installation_date"])
    assert pd.api.types.is_datetime64_any_dtype(tables["failures"]["failure_date"])
    assert pd.api.types.is_datetime64_any_dtype(tables["claims"]["claim_date"])


def test_unknown_table_raises() -> None:
    with pytest.raises(ValueError):
        load_table("nonexistent_table")


def test_real_dataset_passes_validation(tables: dict[str, pd.DataFrame]) -> None:
    report = validate_datasets(tables)
    assert report.passed, report.to_dataframe().query("status == 'FAIL'").to_string(index=False)
    assert report.error_count == 0
    assert report.warning_count == 0
    # Expected missing rejection_reason on Approved claims must be INFO, not FAIL.
    info = [c for c in report.checks if c.check == "Expected missing: claims.rejection_reason"]
    assert len(info) == 1 and info[0].status == "INFO"


def test_duplicate_primary_key_fails(tables: dict[str, pd.DataFrame]) -> None:
    bad = {k: v.copy() for k, v in tables.items()}
    bad["products"] = pd.concat([bad["products"], bad["products"].iloc[[0]]], ignore_index=True)
    report = validate_datasets(bad)
    assert not report.passed
    assert any("products.product_id" in c.check and c.status == "FAIL" for c in report.checks)


def test_invalid_foreign_key_fails(tables: dict[str, pd.DataFrame]) -> None:
    bad = {k: v.copy() for k, v in tables.items()}
    bad["failures"].loc[0, "unit_id"] = "UNIT-DOES-NOT-EXIST"
    report = validate_datasets(bad)
    assert not report.passed
    assert any("failures.unit_id -> units" in c.check and c.status == "FAIL" for c in report.checks)


def test_missing_required_column_fails(tables: dict[str, pd.DataFrame]) -> None:
    bad = {k: v.copy() for k, v in tables.items()}
    bad["claims"] = bad["claims"].drop(columns=["warranty_cost"])
    report = validate_datasets(bad)
    assert not report.passed
    assert any("Schema columns: claims" in c.check and c.status == "FAIL" for c in report.checks)


def test_missing_rejection_reason_on_rejected_claim_fails(tables: dict[str, pd.DataFrame]) -> None:
    bad = {k: v.copy() for k, v in tables.items()}
    rej_idx = bad["claims"].index[bad["claims"]["claim_status"] == "Rejected"][0]
    bad["claims"].loc[rej_idx, "rejection_reason"] = None
    report = validate_datasets(bad)
    assert not report.passed
    assert any("Expected missing: claims.rejection_reason" in c.check and c.status == "FAIL" for c in report.checks)
