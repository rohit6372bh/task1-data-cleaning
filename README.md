# Task 1: Data Cleaning & Preprocessing — Customer Personality Analysis

## 📌 Overview
This repo cleans a messy version of the **Customer Personality Analysis** dataset (Kaggle schema) using **Python (Pandas)**. The goal was to take a raw export full of typical real-world issues — missing values, duplicates, inconsistent text, mixed date formats, wrong data types — and turn it into an analysis-ready dataset.

> **Note on the data:** Kaggle downloads aren't directly reachable from this environment, so `generate_raw_data.py` builds a synthetic dataset that follows the real Customer Personality Analysis column schema (`ID`, `Year_Birth`, `Education`, `Marital_Status`, `Income`, `Kidhome`, `Teenhome`, `Dt_Customer`, spending columns, etc.) and deliberately injects the same kinds of mess you'd find in the real file. `clean_data.py` is the actual deliverable — the cleaning logic applies the same way regardless of which CSV is loaded.

## 📁 Repo Structure
```
.
├── generate_raw_data.py    # builds the synthetic messy dataset
├── clean_data.py            # main cleaning script (the deliverable logic)
├── cleaning_log.txt          # auto-generated step-by-step log from the last run
├── data/
│   ├── customer_personality_raw.csv      # raw/messy input
│   └── customer_personality_cleaned.csv  # final cleaned output
└── README.md
```

## 🧪 Issues Found in the Raw Data
| Issue | Detail |
|---|---|
| Messy headers | Mixed casing, leading/trailing spaces (` ID`, `EDUCATION`, `Income `) |
| Missing values | 117 nulls total across `Income`, `Education`, `Marital_Status`, `Country` + 3 fully blank rows |
| Duplicates | 14 exact duplicate rows |
| Inconsistent text | `Education` and `Marital_Status` in mixed case (`graduation`, `MARRIED `, `single`); `Country` mixing codes and full names (`SP` vs `Spain`, `IND` vs `India`) |
| Inconsistent income format | Some values stored as `$52,000.00` strings instead of numbers; a few negative values |
| Mixed date formats | `Dt_Customer` mixing `dd-mm-yyyy`, `mm/dd/yyyy`, and `yyyy-mm-dd` in the same column |
| Wrong data types | Numeric columns (`ID`, `Year_Birth`, spending columns) loaded as floats/strings due to nulls and stray text |
| Outliers | A couple of `Year_Birth` values of 1899 (clearly invalid) |

## 🛠 Cleaning Steps (`clean_data.py`)
1. **Standardize headers** → lowercase, stripped, underscored (`Marital Status` → `marital_status`)
2. **Drop fully blank rows**
3. **Remove duplicates** → exact duplicate rows, then duplicate `id`s (kept first occurrence)
4. **Standardize text fields** → `education`, `marital_status` converted to consistent Title Case categories; `country` mapped to consistent codes (e.g. `Spain`/`sp`/`SP` → `SP`)
5. **Clean `income`** → stripped `$`/commas and converted to numeric; fixed negative values
6. **Handle missing values** → numeric `income` filled with the median (grouped by education level); categorical fields filled with `"Unknown"` rather than guessed
7. **Standardize dates** → `dt_customer` parsed from three different formats into one consistent `dd-mm-yyyy` format
8. **Fix data types** → all count/spending columns cast to `int`, `income` kept as rounded `float`
9. **Outlier check** → removed records with implausible `year_birth` (< 1920)

Every step prints a before/after count, and the full log is saved to `cleaning_log.txt`.

## ✅ Result
| Metric | Before | After |
|---|---|---|
| Rows | 515 | 498 |
| Columns | 16 | 16 |
| Missing values | 117 | 0 |
| Duplicate rows | 14 | 0 |
| Date formats in `dt_customer` | 3 mixed formats | 1 consistent format (`dd-mm-yyyy`) |
| Income stored as text | yes (some rows) | no — fully numeric |

## ▶️ How to Run
```bash
pip install pandas numpy
python generate_raw_data.py   # (optional) regenerate the raw messy dataset
python clean_data.py          # cleans data/customer_personality_raw.csv -> data/customer_personality_cleaned.csv
```

## 🎓 What I Learned
- How to detect and systematically resolve missing values, duplicates, and inconsistent formatting in Pandas
- Why filling missing values needs judgement: numeric gaps were filled with a grouped median, while categorical gaps were left explicit as `"Unknown"` rather than guessed
- How to safely merge messy category variants (case differences, abbreviations vs. full names) into one consistent set of labels
- How to parse and standardize multiple mixed date formats in the same column
- The importance of checking final dtypes and outlier ranges before calling a dataset "clean"

## 💬 Interview Question Notes
**1. What are missing values and how do you handle them?**
Missing values are gaps where no data was recorded (`NaN`/`null`). They can be handled by dropping rows/columns with too many gaps, filling them with a statistic (mean/median/mode), filling with a placeholder like `"Unknown"`, or using a model-based imputation — the right choice depends on how much data is missing and whether it's safe to assume a typical value.

**2. How do you treat duplicate records?**
Identify them with `.duplicated()` (full-row or by a key column like an ID), inspect a few to make sure they're truly redundant and not legitimately repeated transactions, then remove with `.drop_duplicates()`, usually keeping the first occurrence.

**3. Difference between `dropna()` and `fillna()` in Pandas?**
`dropna()` removes rows/columns containing missing values; `fillna()` replaces missing values with something else (a constant, a statistic, or a forward/backward fill). Use `dropna()` when missing data is rare and rows are easily replaceable; use `fillna()` when dropping would lose too much data.

**4. What is outlier treatment and why is it important?**
Outlier treatment is identifying values that are implausible or far outside the normal range (e.g. a birth year of 1899) and deciding whether to remove, cap, or investigate them. It matters because outliers can distort averages, skew model training, and hide the real patterns in the data.

**5. Explain the process of standardizing data.**
Standardizing means making values consistent in format and representation — fixing casing/spelling differences, unifying units, mapping synonyms to one label (e.g. `USA`/`US`/`us` → `US`), and converting columns to the correct, consistent data type.

**6. How do you handle inconsistent data formats (e.g., date/time)?**
Detect the different formats present, parse each into a proper datetime object (trying multiple format strings or using a flexible parser), then re-export in one chosen, consistent format.

**7. What are common data cleaning challenges?**
Inconsistent formatting and casing, missing values with no clear "correct" fill value, duplicate or conflicting records, mismatched data types, hidden outliers/typos, and merging data that uses different conventions across sources (e.g. country codes vs. country names).

**8. How can you check data quality?**
Check for nulls (`.isnull().sum()`), duplicates (`.duplicated().sum()`), correct dtypes (`.dtypes`), value ranges/outliers (`.describe()`), and consistent categories (`.unique()` / `.value_counts()`) — ideally before and after cleaning to confirm the issues were actually resolved.
