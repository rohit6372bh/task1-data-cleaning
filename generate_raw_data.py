"""
Generates a realistic, intentionally MESSY version of the Kaggle
"Customer Personality Analysis" dataset schema, so we have something
authentic to clean in clean_data.py.

Mess injected on purpose (mirrors common real-world issues):
- Missing values in Income, Marital_Status, Education
- Duplicate rows (exact + near-duplicate by ID)
- Inconsistent text casing/spelling in Education, Marital_Status, Country
- Mixed date formats in Dt_Customer (dd-mm-yyyy, mm/dd/yyyy, yyyy-mm-dd)
- Stray whitespace in string columns
- Income stored as text with currency symbols / commas in some rows
- A few unrealistic outliers (Year_Birth = 1899, negative Income)
- Inconsistent column header casing/spacing
"""

import pandas as pd
import numpy as np
import random

random.seed(42)
np.random.seed(42)

N = 500

educations = ["Graduation", "PhD", "Master", "Basic", "2n Cycle"]
education_messy_variants = {
    "Graduation": ["Graduation", "graduation", "GRADUATION", "Graduation "],
    "PhD": ["PhD", "phd", "Ph.D", " PhD"],
    "Master": ["Master", "master", "MASTER"],
    "Basic": ["Basic", "basic", "BASIC "],
    "2n Cycle": ["2n Cycle", "2N CYCLE", "2n cycle"],
}

marital_status = ["Single", "Married", "Together", "Divorced", "Widow"]
marital_messy_variants = {
    "Single": ["Single", "single", "SINGLE"],
    "Married": ["Married", "married", "MARRIED "],
    "Together": ["Together", "together"],
    "Divorced": ["Divorced", "divorced", "DIVORCED"],
    "Widow": ["Widow", "widow", "Widowed"],
}

countries = ["SP", "CA", "US", "AUS", "GER", "IND", "SA", "ME"]
country_messy_variants = {
    "SP": ["SP", "sp", "Spain"],
    "CA": ["CA", "ca", "Canada"],
    "US": ["US", "us", "USA", "U.S."],
    "AUS": ["AUS", "Australia", "aus"],
    "GER": ["GER", "Germany", "ger"],
    "IND": ["IND", "India", "ind"],
    "SA": ["SA", "South Africa"],
    "ME": ["ME", "Mexico"],
}

rows = []
for i in range(1, N + 1):
    cust_id = 1000 + i
    year_birth = random.randint(1940, 2001)
    edu_base = random.choice(educations)
    education = random.choice(education_messy_variants[edu_base])
    mar_base = random.choice(marital_status)
    marital = random.choice(marital_messy_variants[mar_base])

    income = round(np.random.normal(52000, 20000), 2)
    income = max(income, 1000)
    # Randomly format some incomes as messy text
    income_fmt_choice = random.random()
    if income_fmt_choice < 0.1:
        income_val = f"${income:,.2f}"
    elif income_fmt_choice < 0.15:
        income_val = None  # missing
    else:
        income_val = income

    kidhome = random.choice([0, 0, 0, 1, 1, 2])
    teenhome = random.choice([0, 0, 0, 1, 1, 2])

    # Mixed date formats for Dt_Customer
    day = random.randint(1, 28)
    month = random.randint(1, 12)
    yr = random.randint(2012, 2014)
    date_fmt_choice = random.random()
    if date_fmt_choice < 0.34:
        dt_customer = f"{day:02d}-{month:02d}-{yr}"        # dd-mm-yyyy
    elif date_fmt_choice < 0.67:
        dt_customer = f"{month:02d}/{day:02d}/{yr}"        # mm/dd/yyyy
    else:
        dt_customer = f"{yr}-{month:02d}-{day:02d}"        # yyyy-mm-dd

    recency = random.randint(0, 99)
    mnt_wines = random.randint(0, 1500)
    mnt_fruits = random.randint(0, 200)
    mnt_meat = random.randint(0, 1700)
    mnt_fish = random.randint(0, 250)
    mnt_sweet = random.randint(0, 250)
    mnt_gold = random.randint(0, 350)

    country_base = random.choice(countries)
    country = random.choice(country_messy_variants[country_base])

    # Stray whitespace injection
    if random.random() < 0.15:
        education = f"  {education}  "
    if random.random() < 0.15:
        marital = f" {marital}"
    if random.random() < 0.1:
        country = f"{country} "

    # Outliers
    if random.random() < 0.01:
        year_birth = 1899
    if random.random() < 0.01 and isinstance(income_val, (int, float)) and income_val is not None:
        income_val = -income_val

    rows.append({
        "ID": cust_id,
        "Year_Birth": year_birth,
        "Education": education,
        "Marital_Status": marital,
        "Income": income_val,
        "Kidhome": kidhome,
        "Teenhome": teenhome,
        "Dt_Customer": dt_customer,
        "Recency": recency,
        "MntWines": mnt_wines,
        "MntFruits": mnt_fruits,
        "MntMeatProducts": mnt_meat,
        "MntFishProducts": mnt_fish,
        "MntSweetProducts": mnt_sweet,
        "MntGoldProds": mnt_gold,
        "Country": country,
    })

df = pd.DataFrame(rows)

# Inject missing Marital_Status and Education in some rows
miss_idx_marital = np.random.choice(df.index, size=20, replace=False)
df.loc[miss_idx_marital, "Marital_Status"] = np.nan

miss_idx_edu = np.random.choice(df.index, size=15, replace=False)
df.loc[miss_idx_edu, "Education"] = np.nan

# Inject some missing Country
miss_idx_country = np.random.choice(df.index, size=10, replace=False)
df.loc[miss_idx_country, "Country"] = np.nan

# Create duplicate rows (exact duplicates of existing rows, appended)
dup_rows = df.sample(n=12, random_state=1)
df = pd.concat([df, dup_rows], ignore_index=True)

# Create a couple of fully blank rows (common in manual exports)
blank_rows = pd.DataFrame([{col: np.nan for col in df.columns} for _ in range(3)])
df = pd.concat([df, blank_rows], ignore_index=True)

# Shuffle row order to mimic a real export
df = df.sample(frac=1, random_state=7).reset_index(drop=True)

# Inconsistent header casing/spacing to mimic manual exports
df.columns = [
    " ID", "Year_Birth ", "EDUCATION", "Marital Status", "Income ",
    "kidhome", "TeenHome", "Dt_Customer", "recency", "MntWines",
    "MntFruits", "MntMeatProducts", "MntFishProducts", "MntSweetProducts",
    "MntGoldProds", "Country "
]

df.to_csv("/home/claude/task1/customer_personality_raw.csv", index=False)
print("Raw messy dataset created:", df.shape)
print(df.head(10))
