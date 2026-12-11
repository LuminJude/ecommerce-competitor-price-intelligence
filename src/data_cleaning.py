
import pandas as pd
from pathlib import Path

# Establish the project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Define input and output locations
RAW_FILE = BASE_DIR / "data" / "raw" / "competitor_prices.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"


# 1. Load original data
# def load_raw_data():
#     raw_df = pd.read_csv(RAW_FILE)
#     print("Raw data loaded successfully.")
#     return raw_df
def load_raw_data(file_path=RAW_FILE):
    raw_df = pd.read_csv(file_path)
    print(f"Raw data loaded successfully: {file_path.name}")
    return raw_df

# 2. Clean the data
def clean_data(raw_df):
    df = raw_df.copy()

    # Remove exact duplicate records
    df = df.drop_duplicates()

    # Remove unnecessary spaces from product names
    df["product_name"] = df["product_name"].str.strip()

    # Correct known product-name variations
    df["product_name"] = df["product_name"].replace({
        "redmi note 13": "Redmi Note 13"
    })

    # Convert prices to numeric values
    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    return df


# 3. Separate valid and rejected records
def validate_data(df):

    valid_mask = (
        df["price"].notna()
        & (df["price"] > 0)
        & df["competitor"].notna()
    )

    valid_records = df.loc[valid_mask].copy()
    rejected_records = df.loc[~valid_mask].copy()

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

    rejected_records["rejection_reason"] = (
        rejected_records.apply(explain_rejection, axis=1)
    )

    return valid_records, rejected_records


# 4. Save processed data
def save_outputs(valid_records, rejected_records):

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    valid_records.to_csv(
        OUTPUT_DIR / "cleaned_products.csv",
        index=False
    )

    rejected_records.to_csv(
        OUTPUT_DIR / "rejected_products.csv",
        index=False
    )

    print("Processed files saved successfully.")


# 5. Run the complete pipeline
def main():

    raw_df = load_raw_data()

    cleaned_df = clean_data(raw_df)

    valid_records, rejected_records = validate_data(cleaned_df)

    save_outputs(valid_records, rejected_records)

    print("\nFINAL DATA QUALITY REPORT")
    print("Original records:", len(raw_df))
    print("Records after duplicate removal:", len(cleaned_df))
    print("Valid records:", len(valid_records))
    print("Rejected records:", len(rejected_records))

    print("\nVALID RECORDS")
    print(valid_records)

    print("\nREJECTED RECORDS")
    print(rejected_records)


if __name__ == "__main__":
    main()
