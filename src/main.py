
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

# Find the cheapest competitor price for each product
cheapest_prices = (
    df.groupby("product_name")["price"]
    .min()
    .reset_index()
)

# Rename the price column for clarity
cheapest_prices = cheapest_prices.rename(
    columns={"price": "cheapest_competitor_price"}
)

# Combine our prices with competitor prices
price_comparison = pd.merge(
    our_df,
    cheapest_prices,
    on="product_name",
    how="inner"
)

print("\nMZ-TECHEQUIP VS COMPETITOR PRICING")
print(price_comparison)

# Calculate price difference
price_comparison["price_difference"] = (
    price_comparison["selling_price"]
    - price_comparison["cheapest_competitor_price"]
)

# Identify our market price position
price_comparison["price_position"] = price_comparison[
    "price_difference"
].apply(
    lambda x: "More Expensive" if x > 0
    else "Cheaper" if x < 0
    else "Same Price"
)

print("\nPRICE POSITIONING ANALYSIS")

print(
    price_comparison[
        [
            "product_name",
            "selling_price",
            "cheapest_competitor_price",
            "price_difference",
            "price_position"
        ]
    ]
) 

# Calculate percentage price difference
price_comparison["price_difference_pct"] = (
    price_comparison["price_difference"]
    / price_comparison["cheapest_competitor_price"]
) * 100

print("\nPRICE POSITIONING WITH PERCENTAGE")

print(
    price_comparison[
        [
            "product_name",
            "price_difference",
            "price_difference_pct",
            "price_position"
        ]
    ]
)

# Define minimum acceptable gross margin
target_margin = 5

# Calculate minimum selling price
price_comparison["minimum_selling_price"] = (
    price_comparison["purchase_cost"]
    / (1 - target_margin / 100)
)

# Calculate maximum discount available
price_comparison["maximum_discount"] = (
    price_comparison["selling_price"]
    - price_comparison["minimum_selling_price"]
)

print("\nDISCOUNT FLEXIBILITY ANALYSIS")

print(
    price_comparison[
        [
            "product_name",
            "selling_price",
            "minimum_selling_price",
            "maximum_discount"
        ]
    ].round(2)
)

# Create pricing recommendations

def pricing_recommendation(row):
    if row["price_difference_pct"] > 2:
        return "Review Pricing"
    elif row["price_difference_pct"] > 0:
        return "Monitor Pricing"
    else:
        return "Competitive"


price_comparison["pricing_recommendation"] = (
    price_comparison.apply(pricing_recommendation, axis=1)
)

print("\nPRICING RECOMMENDATIONS")

print(
    price_comparison[
        [
            "product_name",
            "price_difference_pct",
            "gross_margin",
            "pricing_recommendation"
        ]
    ]
)