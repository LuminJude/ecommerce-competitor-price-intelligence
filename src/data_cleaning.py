
import pandas as pd

from pathlib import Path

# Create a sample dataset containing data-quality problems
products = [
    {"product_name": "Samsung Galaxy A55", "competitor": "Store A", "price": 650000, "currency": "NGN"},
    {"product_name": "Samsung Galaxy A55", "competitor": "Store B", "price": 630000, "currency": "NGN"},
    {"product_name": "Samsung Galaxy A55", "competitor": "Store B", "price": 630000, "currency": "NGN"},
    {"product_name": "iPhone 13", "competitor": "Store A", "price": 850000, "currency": "NGN"},
    {"product_name": "iPhone 13", "competitor": "Store B", "price": None, "currency": "NGN"},
    {"product_name": "Redmi Note 13", "competitor": "Store A", "price": 320000, "currency": "NGN"},
    {"product_name": " redmi note 13 ", "competitor": "Store B", "price": 310000, "currency": "NGN"},
    {"product_name": "Tecno Camon 30", "competitor": "Store C", "price": -250000, "currency": "NGN"},
    {"product_name": "Infinix Note 40", "competitor": None, "price": 280000, "currency": "NGN"},
    {"product_name": "Samsung Galaxy A55", "competitor": "Store C", "price": "six hundred thousand", "currency": "NGN"}
]

# df = pd.DataFrame(products) ... old code

# Preserve the original dataset
raw_df = pd.DataFrame(products)

# Create a working copy for cleaning
df = raw_df.copy()

print("RAW PRODUCT DATA")
print(df)


print("\nDATASET INFORMATION")
print(df.info())

print("\nMISSING VALUES")
print(df.isnull().sum())

print("\nDUPLICATE RECORDS")
print(df.duplicated().sum())

print("\nPRODUCT NAMES")
print(df["product_name"].unique())

print("\nPRICE DATA TYPE")
print(df["price"].dtype)


# 1. Remove completely duplicated records
df = df.drop_duplicates()

# 2. Standardise product names
df["product_name"] = (
    df["product_name"]
    .str.strip()
    .str.title()
)

# 3. Convert prices to numeric values
df["price"] = pd.to_numeric(
    df["price"],
    errors="coerce"
)

print("\nDATA AFTER INITIAL CLEANING")
print(df)

print("\nUPDATED DATA TYPES")
print(df.dtypes)

print("\nUPDATED MISSING VALUES")
print(df.isnull().sum())

# Correct known product-name capitalisation
df["product_name"] = df["product_name"].replace({
    "Iphone 13": "iPhone 13"
})

# Identify records with missing or non-positive prices
invalid_price = df["price"].isna() | (df["price"] <= 0)

print("\nRECORDS WITH INVALID PRICES")
print(df.loc[invalid_price])

# Identify records without competitor names
missing_competitor = df["competitor"].isna()

print("\nRECORDS WITH MISSING COMPETITOR")
print(df.loc[missing_competitor])

# Identify records with valid prices and competitor names
valid_records = df.loc[
    df["price"].notna()
    & (df["price"] > 0)
    & df["competitor"].notna()
]

print("\nVALID PRODUCT RECORDS")
print(valid_records)


# Create a dataset of rejected records
rejected_records = df.loc[
    ~(
        df["price"].notna()
        & (df["price"] > 0)
        & df["competitor"].notna()
    )
].copy()

# Explain why each record was rejected
def explain_rejection(row):
    reasons = []

    if pd.isna(row["price"]):
        reasons.append("Missing or invalid price")

    elif row["price"] <= 0:
        reasons.append("Non-positive price")

    if pd.isna(row["competitor"]):
        reasons.append("Missing competitor name")

    return "; ".join(reasons)


rejected_records["rejection_reason"] = rejected_records.apply(
    explain_rejection,
    axis=1
)

print("\nREJECTED PRODUCT RECORDS")
print(rejected_records)

print("\nFINAL VALID RECORDS")
print(valid_records)

# Define the processed data directory
output_dir = Path("data/processed")

# Create the directory if it doesn't exist
output_dir.mkdir(parents=True, exist_ok=True)

# Save valid records
valid_records.to_csv(
    output_dir / "cleaned_products.csv",
    index=False
)

# Save rejected records
rejected_records.to_csv(
    output_dir / "rejected_products.csv",
    index=False
)

print("\nDATA EXPORT COMPLETE")
print("Cleaned and rejected records saved successfully.")