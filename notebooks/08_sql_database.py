# Importing essential files 
from pathlib import Path
import pandas as pd
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
DB_PATH = BASE_DIR / "data" / "voltedge.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# Loading csv files
files = {
    "product_master": "product_master.csv",
    "failure_mode_master": "failure_mode_master.csv",
    "sales_transactions": "sales_transactions.csv",
    "unit_registry": "unit_registry.csv",
    "failure_events": "failure_events.csv",
    "warranty_claims": "warranty_claims.csv"
}

# STEP 1A: DATA SUMMARY 
for file in files.values():
    path = RAW_DIR / file

    print(f"\n{'=' * 70}")
    print(f"FILE: {file}")
    print("=" * 70)

    if not path.exists():
        print("FILE NOT FOUND")
        continue

    df = pd.read_csv(path)

    print(f"Rows: {df.shape[0]:,}")
    print(f"Columns: {df.shape[1]}")

    print("\nCOLUMN NAMES:")
    print(df.columns.tolist())

    print("\nDATA TYPES:")
    print(df.dtypes.to_string())

    print("\nMISSING VALUES:")
    print(df.isnull().sum().to_string())

    print(f"\nDuplicate rows: {df.duplicated().sum():,}")

    print("\nSAMPLE RECORDS:")
    print(df.head(3).to_string(index=False))

# STEP 1B: PRIMARY KEY AND FOREIGN KEY VALIDATION

data = {
    name.replace(".csv", ""): pd.read_csv(RAW_DIR / name)
    for name in files.values()
}

# Candidate primary keys
primary_keys = {
    "product_master": "product_id",
    "failure_mode_master": "failure_mode_id",
    "sales_transactions": "sale_id",
    "unit_registry": "unit_id",
    "failure_events": "unit_id",
    "warranty_claims": "claim_id"
}

print("\n" + "=" * 70)
print("PRIMARY KEY VALIDATION")
print("=" * 70)

for table, key in primary_keys.items():
    df = data[table]
    print(
        f"{table}.{key}: "
        f"{'PASS' if df[key].is_unique else 'FAIL'} "
        f"({df[key].nunique():,} unique / {len(df):,} rows)"
    )

# Foreign key relationships
foreign_keys = [
    ("sales_transactions", "product_id", "product_master", "product_id"),
    ("unit_registry", "sale_id", "sales_transactions", "sale_id"),
    ("unit_registry", "product_id", "product_master", "product_id"),
    ("failure_events", "unit_id", "unit_registry", "unit_id"),
    ("failure_events", "failure_mode", "failure_mode_master", "failure_mode"),
    ("warranty_claims", "unit_id", "unit_registry", "unit_id")
]

print("\n" + "=" * 70)
print("FOREIGN KEY VALIDATION")
print("=" * 70)

for child, child_col, parent, parent_col in foreign_keys:
    invalid = ~data[child][child_col].isin(data[parent][parent_col])
    print(
        f"{child}.{child_col} -> {parent}.{parent_col}: "
        f"{'PASS' if invalid.sum() == 0 else 'FAIL'} "
        f"({invalid.sum():,} unmatched records)"
    )

# SQL Database 
data = {
    table: pd.read_csv(RAW_DIR / filename)
    for table, filename in files.items()
}

# Validate the failure-mode lookup key
assert data["failure_mode_master"]["failure_mode"].is_unique, (
    "Failure mode names must be unique to enforce the relationship."
)

# SQLite connection
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")

# Rebuild tables from source CSVs on each run
conn.executescript("""
DROP TABLE IF EXISTS warranty_claims;
DROP TABLE IF EXISTS failure_events;
DROP TABLE IF EXISTS unit_registry;
DROP TABLE IF EXISTS sales_transactions;
DROP TABLE IF EXISTS failure_mode_master;
DROP TABLE IF EXISTS product_master;

CREATE TABLE product_master (
    product_id TEXT PRIMARY KEY,
    product_model TEXT NOT NULL,
    product_family TEXT NOT NULL,
    rated_current_A INTEGER NOT NULL,
    rated_voltage_V INTEGER NOT NULL,
    breaking_capacity_kA INTEGER NOT NULL,
    warranty_months INTEGER NOT NULL
);

CREATE TABLE failure_mode_master (
    failure_mode_id TEXT PRIMARY KEY,
    failure_mode TEXT NOT NULL UNIQUE,
    component TEXT NOT NULL,
    failure_effect TEXT NOT NULL,
    potential_cause TEXT NOT NULL,
    severity INTEGER NOT NULL,
    occurrence INTEGER NOT NULL,
    detection INTEGER NOT NULL,
    RPN INTEGER NOT NULL,
    RPN_Rank INTEGER NOT NULL
);

CREATE TABLE sales_transactions (
    sale_id TEXT PRIMARY KEY,
    product_id TEXT NOT NULL,
    model TEXT NOT NULL,
    family TEXT NOT NULL,
    region TEXT NOT NULL,
    batch_id TEXT NOT NULL,
    shipment_date TEXT NOT NULL,
    quantity_sold INTEGER NOT NULL,
    FOREIGN KEY (product_id)
        REFERENCES product_master(product_id)
);

CREATE TABLE unit_registry (
    unit_id TEXT PRIMARY KEY,
    sale_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    model TEXT NOT NULL,
    family TEXT NOT NULL,
    region TEXT NOT NULL,
    batch_id TEXT NOT NULL,
    shipment_date TEXT NOT NULL,
    warranty_months INTEGER NOT NULL,
    warranty_end_date TEXT NOT NULL,
    installation_date TEXT NOT NULL,
    FOREIGN KEY (sale_id)
        REFERENCES sales_transactions(sale_id),
    FOREIGN KEY (product_id)
        REFERENCES product_master(product_id)
);

CREATE TABLE failure_events (
    unit_id TEXT PRIMARY KEY,
    sale_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    model TEXT NOT NULL,
    family TEXT NOT NULL,
    region TEXT NOT NULL,
    batch_id TEXT NOT NULL,
    shipment_date TEXT NOT NULL,
    installation_date TEXT NOT NULL,
    warranty_end_date TEXT NOT NULL,
    failure_date TEXT NOT NULL,
    failure_mode TEXT NOT NULL,
    exposure_days INTEGER NOT NULL,
    batch_risk_multiplier REAL NOT NULL,
    failure_age_days INTEGER NOT NULL,
    FOREIGN KEY (unit_id)
        REFERENCES unit_registry(unit_id),
    FOREIGN KEY (failure_mode)
        REFERENCES failure_mode_master(failure_mode)
);

CREATE TABLE warranty_claims (
    claim_id TEXT PRIMARY KEY,
    unit_id TEXT NOT NULL,
    sale_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    model TEXT NOT NULL,
    family TEXT NOT NULL,
    region TEXT NOT NULL,
    batch_id TEXT NOT NULL,
    shipment_date TEXT NOT NULL,
    installation_date TEXT NOT NULL,
    failure_date TEXT NOT NULL,
    claim_date TEXT NOT NULL,
    failure_mode TEXT NOT NULL,
    claim_status TEXT NOT NULL,
    rejection_reason TEXT,
    resolution_date TEXT NOT NULL,
    resolution_days INTEGER NOT NULL,
    warranty_cost REAL NOT NULL,
    FOREIGN KEY (unit_id)
        REFERENCES unit_registry(unit_id)
);
""")

# Import CSV records into the predefined tables
try:
    with conn:
        for table, df in data.items():
            df.to_sql(
                table,
                conn,
                if_exists="append",
                index=False
            )

    print("DATABASE IMPORT COMPLETED")

    # Verify imported row counts
    print("\nIMPORTED ROW COUNTS")
    for table in files:
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]
        print(f"{table}: {count:,}")

    # Check referential integrity
    fk_errors = conn.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    print("\nFOREIGN KEY CHECK:")
    print("PASS" if not fk_errors else fk_errors)

    print("\nDATABASE LOCATION:")
    print(DB_PATH)

except Exception:
    raise

finally:
    conn.close()
