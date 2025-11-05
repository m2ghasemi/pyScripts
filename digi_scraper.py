"""
📄 Script Summary: Digikala Scraper

This Python script automates the process of collecting product and comment data for Samsung mobile phones listed on Digikala.com. It performs the following key tasks:

1. 📦 Product Collection:
   - Connects to Digikala's public API to fetch all Samsung mobile phone listings.
   - Uses pagination to retrieve all available products across multiple pages.
   - Ensures uniqueness by filtering out duplicate product entries.

2. 💬 Comment Extraction:
   - For each product, it queries the comments API to gather user reviews.
   - Handles pagination to collect all comments per product.
   - Includes error handling and polite delays to avoid overwhelming the server.

3. 🧾 Data Aggregation:
   - Compiles product metadata and associated comments into a structured format.
   - Saves the final dataset as a JSON file named `digikala_samsung_mobile_full_data.json`.

4. 📊 Output Summary:
   - Displays total number of products and comments collected.
   - Provides URLs for each product for easy reference.

Dependencies:
- `requests` for HTTP communication
- `tqdm` for progress visualization
- `json` and `time` for data handling and rate limiting

Usage:
Run the script directly to initiate scraping and data export:
    python script_name.py

Note:
This script is intended for educational or analytical use. Be mindful of Digikala's API usage policies and avoid excessive requests.
"""

import requests
import time
import json
from tqdm import tqdm

# Confirmed API endpoint
BASE_PRODUCTS_URL = "https://api.digikala.com/v1/categories/mobile-phone/brands/samsung/search/"
COMMENTS_API = "https://api.digikala.com/v1/product/{product_id}/comments/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Accept-Language": "fa,en;q=0.9",
    "Referer": "https://www.digikala.com/"
}

def fetch_all_products():
    print("📡 Fetching first page to determine total pages...")
    try:
        response = requests.get(BASE_PRODUCTS_URL, headers=HEADERS, params={"page": 1}, timeout=15)
        response.raise_for_status()
        data = response.json()

        if data.get("status") != 200:
            raise Exception(f"API error: status {data.get('status')}")

        pager = data["data"]["pager"]
        total_pages = pager["total_pages"]
        total_items = pager["total_items"]
        print(f"✅ Total: {total_items} products across {total_pages} pages.")

    except Exception as e:
        print(f"❌ Failed to fetch page 1: {e}")
        return []

    # Fetch all pages
    all_products = []
    for page in tqdm(range(1, total_pages + 1), desc="Fetching product pages"):
        try:
            response = requests.get(BASE_PRODUCTS_URL, headers=HEADERS, params={"page": page}, timeout=15)
            response.raise_for_status()
            data = response.json()

            if data.get("status") != 200:
                print(f"⚠️ Skipping page {page} (status {data.get('status')})")
                continue

            products = data["data"]["products"]
            all_products.extend(products)
            time.sleep(1.0)  # Be kind to the server

        except Exception as e:
            print(f"❌ Error on page {page}: {e}")
            # Optionally break or continue
            continue

    print(f"📦 Total products collected: {len(all_products)}")
    return all_products

def fetch_comments(product_id):
    comments = []
    page = 1
    while True:
        try:
            url = COMMENTS_API.format(product_id=product_id)
            response = requests.get(url, headers=HEADERS, params={"page": page}, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get("status") != 200:
                break

            page_comments = data["data"].get("comments", [])
            if not page_comments:
                break

            comments.extend(page_comments)

            # Use comment pagination info
            pagination = data["data"].get("pagination", {})
            if page >= pagination.get("page_count", 1):
                break

            page += 1
            time.sleep(0.7)

        except Exception as e:
            print(f"⚠️ Comment fetch error for product {product_id} on page {page}: {e}")
            break

    return comments

def main():
    print("📱 Digikala Samsung Mobile Scraper (with pager support)")
    print("=" * 60)

    # Step 1: Get all products using pager info
    products = fetch_all_products()
    if not products:
        print("❌ No products found. Exiting.")
        return

    # Remove duplicates (just in case)
    seen = set()
    unique_products = []
    for p in products:
        pid = p["id"]
        if pid not in seen:
            seen.add(pid)
            unique_products.append(p)

    print(f"🧹 Unique products: {len(unique_products)}")

    # Step 2: Fetch comments for each
    results = []
    for product in tqdm(unique_products, desc="Fetching comments"):
        pid = product["id"]
        title = product.get("title_fa", "N/A")

        comments = fetch_comments(pid)
        
        results.append({
            "product_id": pid,
            "title_fa": title,
            "url": f"https://www.digikala.com/product/dp-{pid}/",
            "comment_count": len(comments),
            "comments": comments
        })

    # Step 3: Save to JSON
    output_file = "digikala_samsung_mobile_full_data.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Done! Data saved to '{output_file}'")
    print(f"📊 Total products: {len(results)} | Total comments: {sum(r['comment_count'] for r in results)}")

if __name__ == "__main__":
    main()
