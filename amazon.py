import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

def amazon_scraper(product_name, price_limit, max_pages=5):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/91.0.4472.124 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }

    results = []

    for page in range(1, max_pages + 1):
        search_url = f"https://www.amazon.in/s?k={product_name.replace(' ', '+')}&page={page}"
        response = requests.get(search_url, headers=headers)

        if response.status_code != 200:
            print(f"⚠️ Failed to fetch page {page}")
            continue

        soup = BeautifulSoup(response.content, "html.parser")

        for item in soup.select("div.s-main-slot div[data-component-type='s-search-result']"):
            try:
                title = item.h2.text.strip()
                brand = title.split()[0] if title else "N/A"

                # Price
                price_whole = item.select_one("span.a-price-whole")
                price_fraction = item.select_one("span.a-price-fraction")
                if price_whole:
                    price = float(price_whole.text.replace(",", "") + "." + (price_fraction.text if price_fraction else "0"))
                else:
                    continue  # skip if no price

                if price > price_limit:
                    continue  # skip if above limit

                # Rating
                rating = item.select_one("span.a-icon-alt")
                rating = rating.text if rating else "N/A"

                # Reviews
                reviews = item.select_one("span.a-size-base")
                reviews = reviews.text if reviews else "0"

                # Availability (search page doesn’t show exact stock info)
                availability = "Available" if price else "Not Available"

                results.append({
                    "Title": title,
                    "Brand": brand,
                    "Price (₹)": price,
                    "Rating": rating,
                    "Reviews": reviews,
                    "Availability": availability
                })
            except:
                continue

        print(f"✅ Page {page} scraped, {len(results)} total items so far...")
        time.sleep(2)  # delay to avoid being blocked

    return results


if __name__ == "__main__":
    product = input("Enter product name: ")
    limit = float(input("Enter price limit: "))

    items = amazon_scraper(product, limit, max_pages=5)

    if items:
        csv_file = f"{product}_results.csv"
        pd.DataFrame(items).to_csv(csv_file, index=False)
        print(f"\n✅ {len(items)} items found and saved to {csv_file}")
    else:
        print("⚠️ No items found within the given price range.")