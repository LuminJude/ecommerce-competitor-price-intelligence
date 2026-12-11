
import requests
import pandas as pd
from datetime import datetime

from bs4 import BeautifulSoup
from pathlib import Path


def fetch_page(url):

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        return response.text

    except requests.RequestException as error:

        print(f"Unable to retrieve {url}")
        print("Error:", error)

        return None


def scrape_products(html, competitor):

    soup = BeautifulSoup(html, "html.parser")

    products = soup.select("div.thumbnail")

    scraped_data = []

    for product in products:

        name_element = product.select_one("a.title")
        price_element = product.select_one("h4.price")

        if name_element and price_element:

            product_name = name_element.get("title", "").strip()
            price_text = price_element.get_text(strip=True)

            try:
                price = float(
                    price_text.replace("$", "").replace(",", "")
                )

                if not product_name or price <= 0:
                    continue

                scraped_data.append({
                    "product_name": product_name,
                    "competitor": competitor,
                    "price": price,
                    "currency": "USD",
                    "captured_at": datetime.now().isoformat(timespec="seconds")
                })

            except ValueError:
                print("Invalid price encountered:", price_text)
                continue

    return pd.DataFrame(scraped_data)


def scrape_multiple_pages(pages):

    all_products = []

    for page in pages:

        print(f"\nSCRAPING: {page['competitor']}")

        html = fetch_page(page["url"])

        if html is None:
            continue

        products_df = scrape_products(
            html,
            page["competitor"]
        )

        print("Products collected:", len(products_df))

        all_products.append(products_df)

    if not all_products:
        return pd.DataFrame(
            columns=[
                "product_name",
                "competitor",
                "price",
                "currency",
                "captured_at"
            ]
        )

    return pd.concat(all_products, ignore_index=True)


if __name__ == "__main__":

    pages = [
        {
            "url": "https://webscraper.io/test-sites/e-commerce/static/computers/laptops",
            "competitor": "WebScraper Test Store"
        },
        {
            "url": "https://webscraper.io/test-sites/e-commerce/static/computers/tablets",
            "competitor": "WebScraper Test Store"
        }
    ]

    products_df = scrape_multiple_pages(pages)

    print("\nCOMBINED SCRAPED DATA")
    print(products_df)

    print("\nTOTAL PRODUCTS:", len(products_df))

    BASE_DIR = Path(__file__).resolve().parent.parent

    output_file = BASE_DIR / "data" / "raw" / "scraped_prices.csv"

    products_df.to_csv(output_file, index=False)

    print("\nScraped data saved to:", output_file)
