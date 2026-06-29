"""
Task 1: Data Cleaning and Preprocessing
Dataset: Customer Personality Analysis (Kaggle schema)

This script takes the raw, messy CSV and produces a cleaned dataset,
printing a step-by-step log of every change made (counts before/after).
"""

import pandas as pd
import numpy as np

RAW_PATH = "/home/claude/task1/customer_personality_raw.csv"
CLEAN_PATH = "/home/claude/task1/customer_personality_cleaned.csv"

log = []  # collects human-readable lines for the summary report


def report(line):
    print(line)
    log.append(line)


# ---------------------------------------------------------------
# 1. LOAD
# ---------------------------------------------------------------
df = pd.read_csv(RAW_PATH)
report(f"Loaded raw dataset: {df.shape[0]} rows, {df.shape[1]} columns")

# ---------------------------------------------------------------
# 2. CLEAN COLUMN HEADERS (lowercase, no spaces, no special chars)
# ---------------------------------------------------------------
original_cols = df.columns.tolist()
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
    .str.replace(r"[^a-z0-9_]", "", regex=True)
)
report(f"\nStep 1: Standardized column headers")
report(f"  Before: {original_cols}")
report(f"  After:  {df.columns.tolist()}")

# ---------------------------------------------------------------
# 3. DROP FULLY BLANK ROWS
# ---------------------------------------------------------------
before = len(df)
df = df.dropna(how="all")
report(f"\nStep 2: Dropped fully blank rows -> removed {before - len(df)} rows")

# ---------------------------------------------------------------
# 4. REMOVE DUPLICATES
# ---------------------------------------------------------------
before = len(df)
exact_dupes = df.duplicated().sum()
df = df.drop_duplicates()
report(f"\nStep 3: Removed exact duplicate rows -> removed {before - len(df)} rows "
       f"(detected {exact_dupes} duplicates)")

# Duplicate IDs (same customer, possibly differing other fields) — keep first occurrence
before = len(df)
id_dupes = df.duplicated(subset=["id"]).sum()
df = df.drop_duplicates(subset=["id"], keep="first")
report(f"Step 3b: Removed rows with duplicate 'id' (keeping first) -> "
       f"removed {before - len(df)} rows (detected {id_dupes} duplicate IDs)")

# ---------------------------------------------------------------
# 5. STANDARDIZE TEXT COLUMNS
# ---------------------------------------------------------------

def clean_text(series):
    return series.astype(str).str.strip().replace({"nan": np.nan, "None": np.nan})


df["education"] = (
    clean_text(df["education"])
    .str.title()
    .replace({"2N Cycle": "2n Cycle", "Phd": "PhD", "Ph.D": "PhD"})
)
df["marital_status"] = clean_text(df["marital_status"]).str.title().replace({"Widowed": "Widow"})

country_map = {
    "spain": "SP", "sp": "SP",
    "canada": "CA", "ca": "CA",
    "us": "US", "usa": "US", "u.s.": "US",
    "australia": "AUS", "aus": "AUS",
    "germany": "GER", "ger": "GER",
    "india": "IND", "ind": "IND",
    "south africa": "SA", "sa": "SA",
    "mexico": "ME", "me": "ME",
}
df["country"] = clean_text(df["country"]).str.lower().map(country_map).fillna(
    clean_text(df["country"])
)
df["country"] = df["country"].str.upper()

report(f"\nStep 4: Standardized text fields")
report(f"  'education' -> consistent Title Case categories: {sorted(df['education'].dropna().unique())}")
report(f"  'marital_status' -> consistent Title Case categories: {sorted(df['marital_status'].dropna().unique())}")
report(f"  'country' -> mapped to consistent 2-3 letter codes: {sorted(df['country'].dropna().unique())}")

# ---------------------------------------------------------------
# 6. CLEAN INCOME (strip $ and commas, convert to float)
# ---------------------------------------------------------------
def parse_income(val):
    if pd.isna(val):
        return np.nan
    if isinstance(val, str):
        val = val.replace("$", "").replace(",", "").strip()
        try:
            return float(val)
        except ValueError:
            return np.nan
    return float(val)


df["income"] = df["income"].apply(parse_income)

# Fix negative incomes (data entry errors) -> take absolute value
neg_count = (df["income"] < 0).sum()
df["income"] = df["income"].abs()
report(f"\nStep 5: Cleaned 'income' column")
report(f"  Converted currency-formatted strings (e.g. '$52,000.00') to numeric")
report(f"  Fixed {neg_count} negative income value(s) by taking absolute value")

# ---------------------------------------------------------------
# 7. HANDLE MISSING VALUES
# ---------------------------------------------------------------
nulls_before = df.isnull().sum()

# Income: fill with median (robust to outliers), grouped by education level where possible
df["income"] = df.groupby("education")["income"].transform(
    lambda x: x.fillna(x.median())
)
df["income"] = df["income"].fillna(df["income"].median())

# Categorical fields: fill with "Unknown" rather than guessing
for col in ["education", "marital_status", "country"]:
    df[col] = df[col].fillna("Unknown")

nulls_after = df.isnull().sum()
report(f"\nStep 6: Handled missing values")
report(f"  'income' missing values filled using median income (grouped by education)")
report(f"  'education', 'marital_status', 'country' missing values filled with 'Unknown'")
report(f"  Null counts before:\n{nulls_before[nulls_before > 0].to_string()}")
report(f"  Null counts after:\n{nulls_after[nulls_after > 0].to_string() if nulls_after.sum() else '  (none remaining)'}")

# ---------------------------------------------------------------
# 8. FIX DATE FORMAT (Dt_Customer -> consistent datetime, then dd-mm-yyyy string)
# ---------------------------------------------------------------
def parse_mixed_date(val):
    if pd.isna(val):
        return pd.NaT
    for fmt in ("%d-%m-%Y", "%m/%d/%Y", "%Y-%m-%d"):
        try:
            return pd.to_datetime(val, format=fmt)
        except (ValueError, TypeError):
            continue
    return pd.to_datetime(val, errors="coerce", dayfirst=True)


df["dt_customer"] = df["dt_customer"].apply(parse_mixed_date)
unparsed = df["dt_customer"].isna().sum()
df["dt_customer"] = df["dt_customer"].dt.strftime("%d-%m-%Y")

report(f"\nStep 7: Standardized 'dt_customer' to a consistent dd-mm-yyyy format")
report(f"  Parsed three mixed input formats (dd-mm-yyyy, mm/dd/yyyy, yyyy-mm-dd)")
report(f"  Rows that failed to parse into a valid date: {unparsed}")

# ---------------------------------------------------------------
# 9. FIX DATA TYPES
# ---------------------------------------------------------------
int_cols = ["id", "year_birth", "kidhome", "teenhome", "recency",
            "mntwines", "mntfruits", "mntmeatproducts", "mntfishproducts",
            "mntsweetproducts", "mntgoldprods"]

for col in int_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Any rows missing core numeric identifiers (id) are unusable -> drop
before = len(df)
df = df.dropna(subset=["id"])
report(f"\nStep 8: Dropped rows with missing 'id' (unusable records) -> "
       f"removed {before - len(df)} rows")

for col in int_cols:
    df[col] = df[col].fillna(df[col].median()).astype(int)

df["income"] = df["income"].round(2)

report(f"Step 8b: Converted numeric columns to proper int dtype: {int_cols}")
report(f"  'income' kept as float, rounded to 2 decimals")

# ---------------------------------------------------------------
# 10. OUTLIER CHECK (year_birth)
# ---------------------------------------------------------------
outliers = df[df["year_birth"] < 1920]
report(f"\nStep 9: Outlier check on 'year_birth'")
report(f"  Found {len(outliers)} record(s) with implausible birth year (< 1920)")
df = df[df["year_birth"] >= 1920]
report(f"  Removed those {len(outliers)} record(s) as data entry errors")

# ---------------------------------------------------------------
# 11. FINAL DTYPE SUMMARY
# ---------------------------------------------------------------
df = df.reset_index(drop=True)
report(f"\nFinal cleaned dataset: {df.shape[0]} rows, {df.shape[1]} columns")
report(f"\nFinal dtypes:\n{df.dtypes.to_string()}")

# ---------------------------------------------------------------
# 12. SAVE
# ---------------------------------------------------------------
df.to_csv(CLEAN_PATH, index=False)
report(f"\nSaved cleaned dataset to: {CLEAN_PATH}")

with open("/home/claude/task1/cleaning_log.txt", "w") as f:
    f.write("\n".join(log))

print("\n--- Sample of cleaned data ---")
print(df.head(10).to_string())
