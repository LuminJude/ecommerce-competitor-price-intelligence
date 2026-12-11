import sqlite3
from pathlib import Path

import pandas as pd
from datetime import datetime


# Establish the project directory
BASE_DIR = Path(__file__).resolve().parent

# Define the database location
DB_PATH = BASE_DIR.parent / "data" / "price_intelligence.db"


# Function to create a connection to the SQLite database
def create_connection():
    connection = sqlite3.connect(DB_PATH)
    print("Database connection successful.")
    return connection


# Function to create the competitor_prices table in the database
def create_table(connection):

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS competitor_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            competitor TEXT NOT NULL,
            price REAL NOT NULL,
            currency TEXT NOT NULL,
            captured_at TEXT NOT NULL,
            source_file TEXT NOT NULL DEFAULT 'legacy'
        )
    """)

    # Check whether source_file already exists.
    cursor.execute("PRAGMA table_info(competitor_prices)")
    columns = [column[1] for column in cursor.fetchall()]

    # Add it to an existing database if necessary.
    if "source_file" not in columns:
        cursor.execute("""
            ALTER TABLE competitor_prices
            ADD COLUMN source_file TEXT NOT NULL DEFAULT 'legacy'
        """)

    connection.commit()

    print("Competitor prices table created successfully.")



# Function to inspect the structure of the competitor_prices table
def inspect_table(connection):

    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(competitor_prices)")

    columns = cursor.fetchall()

    print("\nDATABASE TABLE STRUCTURE")

    for column in columns:
        print(column)

# Function to insert records into the competitor_prices table
# def insert_records(connection, csv_file):

#     # Load records
#     df = pd.read_csv(csv_file)

#     # Generate the capture timestamp
#     captured_at = datetime.now().isoformat(timespec="seconds")

#     cursor = connection.cursor()

#     for _, row in df.iterrows():

#         cursor.execute("""
#             INSERT INTO competitor_prices
#             (product_name, competitor, price, currency, captured_at)
#             VALUES (?, ?, ?, ?, ?)
#         """, (
#             row["product_name"],
#             row["competitor"],
#             row["price"],
#             row["currency"],
#             captured_at
#         ))

#     connection.commit()

#     print(f"{len(df)} records inserted successfully.")


def insert_records(connection, records, source_file):

    if records.empty:
        print("No valid records to insert.")
        return

    cursor = connection.cursor()

    inserted = 0
    skipped = 0

    for _, row in records.iterrows():

        has_timestamp = (
            "captured_at" in records.columns
            and pd.notna(row.get("captured_at"))
        )

        if has_timestamp:
            captured_at = row["captured_at"]
        else:
            captured_at = datetime.now().isoformat(
                timespec="microseconds"
            )

        if has_timestamp:

            cursor.execute("""
                SELECT id
                FROM competitor_prices
                WHERE product_name = ?
                AND competitor = ?
                AND price = ?
                AND currency = ?
                AND captured_at = ?
                AND source_file = ?
            """, (
                row["product_name"],
                row["competitor"],
                row["price"],
                row["currency"],
                captured_at,
                source_file
            ))

        else:

            cursor.execute("""
                SELECT id
                FROM competitor_prices
                WHERE product_name = ?
                AND competitor = ?
                AND price = ?
                AND currency = ?
                AND source_file = ?
            """, (
                row["product_name"],
                row["competitor"],
                row["price"],
                row["currency"],
                source_file
            ))

        if cursor.fetchone():
            skipped += 1
            continue

        cursor.execute("""
            INSERT INTO competitor_prices
            (
                product_name,
                competitor,
                price,
                currency,
                captured_at,
                source_file
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            row["product_name"],
            row["competitor"],
            row["price"],
            row["currency"],
            captured_at,
            source_file
        ))

        inserted += 1

    connection.commit()

    print(f"Records inserted: {inserted}")
    print(f"Duplicate records skipped: {skipped}")


# Function to retrieve and display records from the competitor_prices table
def retrieve_records(connection):

    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM competitor_prices
    """)

    records = cursor.fetchall()

    print("\nSTORED COMPETITOR PRICES")

    for record in records:
        print(record)

    print(f"\nTotal records in database: {len(records)}")

# Function to query competitor prices for a specific product
def query_product(connection, product_name):

    cursor = connection.cursor()

    cursor.execute("""
        SELECT product_name, competitor, price, currency
        FROM competitor_prices
        WHERE product_name = ?
    """, (product_name,))

    records = cursor.fetchall()

    print(f"\nPRICE COMPARISON: {product_name}")

    for record in records:
        print(record)

    print(f"Total matching records: {len(records)}")

# Function to retrieve historical prices for a product
def get_price_history(connection, product_name):

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            product_name,
            competitor,
            price,
            currency,
            captured_at
        FROM competitor_prices
        WHERE product_name = ?
        ORDER BY captured_at ASC
    """, (product_name,))

    records = cursor.fetchall()

    print(f"\nPRICE HISTORY: {product_name}")

    for record in records:
        print(record)

    print(f"Total historical records: {len(records)}")

# Function to calculate historical price movements

def get_price_changes(connection, product_name):

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            product_name,
            competitor,
            currency,
            price,
            previous_price,
            price - previous_price AS price_change,
            ROUND(
                ((price - previous_price) / previous_price) * 100,
                2
            ) AS percentage_change
        FROM (
            SELECT
                product_name,
                competitor,
                currency,
                price,
                captured_at,
                id,
                LAG(price) OVER (
                    PARTITION BY product_name, competitor, currency
                    ORDER BY captured_at, id
                ) AS previous_price
            FROM competitor_prices
            WHERE product_name = ?
        )
        ORDER BY competitor, currency, captured_at, id
    """, (product_name,))

    records = cursor.fetchall()

    print(f"\nPRICE MOVEMENTS: {product_name}")

    for record in records:
        print(record)

# Function to find the cheapest competitor price for a specific product
def find_cheapest_competitor(connection, product_name, currency="NGN"):

    cursor = connection.cursor()

    cursor.execute("""
        SELECT product_name, competitor, price, currency
        FROM competitor_prices
        WHERE product_name = ? AND currency = ?
        ORDER BY price ASC
        LIMIT 1
    """, (product_name, currency))

    result = cursor.fetchone()

    print(f"\nCHEAPEST COMPETITOR: {product_name}")

    if result:
        print("Product:", result[0])
        print("Competitor:", result[1])
        print("Price:", result[2], result[3])
    else:
        print("No matching records found.")

# Function to provide a summary of pricing for all products
def pricing_summary(connection):

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            product_name,
            currency,
            COUNT(*) AS number_of_competitors,
            MIN(price) AS lowest_price,
            MAX(price) AS highest_price,
            AVG(price) AS average_price
        FROM competitor_prices
        GROUP BY product_name, currency
    """)

    results = cursor.fetchall()

    print("\nPRODUCT PRICING SUMMARY")

    for row in results:
        print(row)


# Function to retrieve the latest price for each competitor
def get_latest_prices(connection, product_name, currency="NGN"):

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            product_name,
            competitor,
            price,
            currency,
            captured_at
        FROM competitor_prices AS current
        WHERE product_name = ? AND currency = ?
        AND captured_at = (
            SELECT MAX(previous.captured_at)
            FROM competitor_prices AS previous
            WHERE previous.product_name = current.product_name
            AND previous.competitor = current.competitor
            AND previous.currency = current.currency
        )
        ORDER BY price ASC
    """, (product_name, currency))

    records = cursor.fetchall()

    print(f"\nLATEST COMPETITOR PRICES: {product_name}")

    for record in records:
        print(record)


# Function to retrieve and display scraped prices from the database
def get_scraped_prices(connection):
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            product_name,
            competitor,
            price,
            currency,
            captured_at,
            source_file
        FROM competitor_prices
        WHERE source_file = 'web_scraper_test'
        ORDER BY captured_at DESC
    """)

    records = cursor.fetchall()

    print("\nSCRAPED PRODUCTS IN DATABASE")

    for record in records:
        print(record)

    print("\nTotal scraped records:", len(records))

#Execution block
if __name__ == "__main__":
    connection = create_connection()

    create_table(connection)

    second_batch = BASE_DIR.parent / "data" / "raw" / "competitor_prices_day7.csv"

    #insert_records(connection, second_batch)

    inspect_table(connection)

    #insert_records(connection)

    query_product(connection, "Samsung Galaxy A55")

    find_cheapest_competitor(connection, "Samsung Galaxy A55")

    pricing_summary(connection)

    retrieve_records(connection)

    get_price_history(connection, "Samsung Galaxy A55")

    get_price_changes(connection, "Samsung Galaxy A55")

    get_latest_prices(connection, "Samsung Galaxy A55")

    connection.close()    
