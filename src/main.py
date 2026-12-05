
import pandas as pd

# 1. Create sample competitor product data
products = [
    {
        "product_name": "Samsung Galaxy A55",
        "competitor": "Store A",
        "price": 650000,
        "currency": "NGN"
    },
    {
        "product_name": "Samsung Galaxy A55",
        "competitor": "Store B",
        "price": 630000,
        "currency": "NGN"
    },
    {
        "product_name": "iPhone 13",
        "competitor": "Store A",
        "price": 850000,
        "currency": "NGN"
    },
    {
        "product_name": "iPhone 13",
        "competitor": "Store B",
        "price": 870000,
        "currency": "NGN"
    },
    {
        "product_name": "Redmi Note 13",
        "competitor": "Store A",
        "price": 320000,
        "currency": "NGN"
    }
]

# MZ-TECHEQUIP's own product pricing
our_products = [
    {
        "product_name": "Samsung Galaxy A55",
        "purchase_cost": 580000,
        "selling_price": 640000,
        "currency": "NGN"
    },
    {
        "product_name": "iPhone 13",
        "purchase_cost": 800000,
        "selling_price": 860000,
        "currency": "NGN"
    },
    {
        "product_name": "Redmi Note 13",
        "purchase_cost": 290000,
        "selling_price": 330000,
        "currency": "NGN"
    }
]

# Create a DataFrame for MZ-TECHEQUIP's own products
our_df = pd.DataFrame(our_products)

# 2. Convert the data into a Pandas DataFrame
df = pd.DataFrame(products)

# 3. Display the complete dataset
print("COMPETITOR PRODUCT DATA")
print(df)

# 4. Calculate pricing statistics
print("\nPRICING SUMMARY")

summary = df.groupby("product_name")["price"].agg(
    ["min", "max", "mean"]
)

print(summary)

print("\nCHEAPEST COMPETITOR")

cheapest = df.loc[df.groupby("product_name")["price"].idxmin()]

print(cheapest[["product_name", "competitor", "price"]])

# Calculate gross profit
our_df["gross_profit"] = (
    our_df["selling_price"] - our_df["purchase_cost"]
)

# Calculate gross profit margin
our_df["gross_margin"] = (
    our_df["gross_profit"] / our_df["selling_price"]
) * 100

print("\nMZ-TECHEQUIP PROFITABILITY ANALYSIS")
print(our_df)