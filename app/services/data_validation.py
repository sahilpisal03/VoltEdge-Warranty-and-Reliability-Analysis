"""Startup data quality and integrity validation for VoltEdge datasets."""

from dataclasses import dataclass, field

import pandas as pd

from app.config.settings import (
    BASELINE_COUNTS,
    REQUIRED_COLUMNS,
    VALID_CLAIM_STATUSES,
    VALID_FAMILIES,
    VALID_REGIONS,
)


@dataclass
class ValidationCheck:
    """Single validation result row."""

    check: str
    status: str  # "PASS", "WARN", "FAIL", or "INFO"
    details: str


@dataclass
class ValidationReport:
    """Aggregated validation outcome across all tables."""

    checks: list[ValidationCheck] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not any(c.status == "FAIL" for c in self.checks)

    @property
    def error_count(self) -> int:
        return sum(1 for c in self.checks if c.status == "FAIL")

    @property
    def warning_count(self) -> int:
        return sum(1 for c in self.checks if c.status == "WARN")

    def to_dataframe(self) -> pd.DataFrame:
        return pd.DataFrame([{"check": c.check, "status": c.status, "details": c.details} for c in self.checks])


def _add(report: ValidationReport, check: str, ok: bool, ok_msg: str, fail_msg: str, level: str = "FAIL") -> None:
    report.checks.append(ValidationCheck(check=check, status="PASS" if ok else level, details=ok_msg if ok else fail_msg))


def validate_datasets(tables: dict[str, pd.DataFrame]) -> ValidationReport:
    """Validate schemas, keys, foreign keys, dates, categories, nulls, and baselines.

    Does not mutate input DataFrames and treats missing ``rejection_reason`` on
    approved warranty claims as expected (INFO), not a failure.
    """
    report = ValidationReport()

    # 1. Required tables and columns
    missing_tables = [t for t in REQUIRED_COLUMNS if t not in tables]
    _add(
        report,
        "Required tables present",
        not missing_tables,
        f"{len(REQUIRED_COLUMNS)} tables loaded",
        f"Missing tables: {missing_tables}",
    )
    if missing_tables:
        return report

    for name, req_cols in REQUIRED_COLUMNS.items():
        missing_cols = [c for c in req_cols if c not in tables[name].columns]
        _add(
            report,
            f"Schema columns: {name}",
            not missing_cols,
            f"{len(req_cols)} required columns present",
            f"Missing columns: {missing_cols}",
        )
    if not report.passed:
        return report

    products = tables["products"]
    failure_modes = tables["failure_modes"]
    sales = tables["sales"]
    units = tables["units"]
    failures = tables["failures"]
    claims = tables["claims"]

    # 2. Primary key uniqueness
    pk_map = {
        "products": (products, "product_id"),
        "failure_modes": (failure_modes, "failure_mode_id"),
        "sales": (sales, "sale_id"),
        "units": (units, "unit_id"),
        "failures": (failures, "unit_id"),
        "claims": (claims, "claim_id"),
    }
    for name, (df, pk) in pk_map.items():
        null_pk = int(df[pk].isna().sum())
        dups = int(df[pk].duplicated().sum())
        _add(
            report,
            f"Primary key unique: {name}.{pk}",
            null_pk == 0 and dups == 0,
            f"{len(df):,} unique records",
            f"nulls={null_pk}, duplicates={dups}",
        )

    # 3. Foreign key integrity
    fk_checks = [
        ("sales.product_id -> products", sales["product_id"], products["product_id"]),
        ("units.sale_id -> sales", units["sale_id"], sales["sale_id"]),
        ("units.product_id -> products", units["product_id"], products["product_id"]),
        ("failures.unit_id -> units", failures["unit_id"], units["unit_id"]),
        ("failures.failure_mode -> failure_modes", failures["failure_mode"], failure_modes["failure_mode"]),
        ("claims.unit_id -> failures", claims["unit_id"], failures["unit_id"]),
    ]
    for label, child, parent in fk_checks:
        unmatched = int((~child.isin(parent)).sum())
        _add(
            report,
            f"Foreign key: {label}",
            unmatched == 0,
            "All references valid",
            f"{unmatched:,} unmatched references",
        )

    # 4. Relationship check: sales quantity vs registered units
    qty_sum = int(sales["quantity_sold"].sum())
    unit_cnt = int(len(units))
    _add(
        report,
        "Sales quantity matches registered units",
        qty_sum == unit_cnt,
        f"{qty_sum:,} sold = {unit_cnt:,} registered",
        f"sold={qty_sum:,}, registered={unit_cnt:,}",
    )

    # 5. Missing values (allow expected missing rejection_reason on Approved claims)
    unexpected_nulls = []
    for name, df in tables.items():
        for col in df.columns:
            null_cnt = int(df[col].isna().sum())
            if null_cnt == 0:
                continue
            if name == "claims" and col == "rejection_reason":
                rejected_nulls = int(df.loc[df["claim_status"] == "Rejected", "rejection_reason"].isna().sum())
                approved_nulls = int(df.loc[df["claim_status"] == "Approved", "rejection_reason"].isna().sum())
                report.checks.append(
                    ValidationCheck(
                        check="Expected missing: claims.rejection_reason",
                        status="INFO" if rejected_nulls == 0 else "FAIL",
                        details=(
                            f"{approved_nulls:,} missing on Approved claims (expected); "
                            f"{rejected_nulls:,} missing on Rejected claims"
                        ),
                    )
                )
            else:
                unexpected_nulls.append(f"{name}.{col}={null_cnt}")

    _add(
        report,
        "No unexpected missing values",
        not unexpected_nulls,
        "0 unexpected nulls across all tables",
        f"Unexpected nulls: {', '.join(unexpected_nulls)}",
    )

    # 6. Exact duplicate rows
    dup_tables = [f"{name}={int(df.duplicated().sum())}" for name, df in tables.items() if df.duplicated().any()]
    _add(
        report,
        "No exact duplicate rows",
        not dup_tables,
        "0 duplicate rows",
        f"Duplicates found: {', '.join(dup_tables)}",
    )

    # 7. Date ordering checks (normalized calendar dates)
    date_checks = [
        ("units: install >= shipment", units["installation_date"], units["shipment_date"]),
        ("failures: failure >= install", failures["failure_date"], failures["installation_date"]),
        ("claims: claim >= failure", claims["claim_date"], claims["failure_date"]),
        ("claims: resolution >= claim", claims["resolution_date"], claims["claim_date"]),
    ]
    for label, later, earlier in date_checks:
        bad = int((later.dt.normalize() < earlier.dt.normalize()).sum())
        _add(report, f"Date order: {label}", bad == 0, "0 violations", f"{bad:,} invalid date order rows")

    # 8. Categorical domain checks
    bad_fam = int((~units["family"].isin(VALID_FAMILIES)).sum())
    bad_reg = int((~units["region"].isin(VALID_REGIONS)).sum())
    bad_status = int((~claims["claim_status"].isin(VALID_CLAIM_STATUSES)).sum())
    _add(
        report,
        "Valid categorical domains",
        bad_fam == 0 and bad_reg == 0 and bad_status == 0,
        "Families, regions, and claim statuses valid",
        f"invalid families={bad_fam}, regions={bad_reg}, statuses={bad_status}",
    )

    # 9. Numeric sanity checks
    bad_qty = int((sales["quantity_sold"] <= 0).sum())
    bad_cost = int((claims["warranty_cost"] < 0).sum())
    bad_res = int((claims["resolution_days"] < 0).sum())
    bad_age = int((failures["failure_age_days"] < 0).sum())
    _add(
        report,
        "Valid numeric ranges",
        bad_qty == 0 and bad_cost == 0 and bad_res == 0 and bad_age == 0,
        "Quantities, costs, resolution days, and failure ages valid",
        f"qty<=0: {bad_qty}, cost<0: {bad_cost}, res_days<0: {bad_res}, age<0: {bad_age}",
    )

    # 10. Baseline count check (WARN if different, e.g. on custom filtered test fixture)
    mismatches = []
    checks = {
        "products": len(products),
        "failure_modes": len(failure_modes),
        "units": int(units["unit_id"].nunique()),
        "failures": int(failures["unit_id"].nunique()),
        "claims": int(claims["claim_id"].nunique()),
        "approved_claims": int((claims["claim_status"] == "Approved").sum()),
        "rejected_claims": int((claims["claim_status"] == "Rejected").sum()),
    }
    for key, actual in checks.items():
        if actual != BASELINE_COUNTS[key]:
            mismatches.append(f"{key}={actual} (expected {BASELINE_COUNTS[key]})")
    total_cost = round(float(claims["warranty_cost"].sum()), 2)
    if abs(total_cost - BASELINE_COUNTS["total_warranty_cost"]) > 0.01:
        mismatches.append(f"total_warranty_cost={total_cost:.2f} (expected {BASELINE_COUNTS['total_warranty_cost']:.2f})")

    _add(
        report,
        "Phase A baseline counts match",
        not mismatches,
        "All counts and warranty cost match Phase A baseline",
        "; ".join(mismatches),
        level="WARN",
    )

    return report
