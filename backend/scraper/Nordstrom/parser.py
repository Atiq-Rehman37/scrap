
import re
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import urljoin

from bs4 import BeautifulSoup


BASE_URL = "https://www.nordstrom.com"

# USD to PKR reference rate (update periodically)
USD_TO_PKR = Decimal("276.417")


def convert_price_to_pkr(price_text):
    if not price_text:
        return None

    # Take the first USD price in a range
    # Example: "$150 – $170" -> 150
    match = re.search(
        r"\$\s*([\d,]+(?:\.\d{1,2})?)",
        price_text
    )

    if not match:
        return None

    usd_price = Decimal(
        match.group(1).replace(",", "")
    )

    pkr_price = usd_price * USD_TO_PKR

    return int(
        pkr_price.quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
    )


def parse_product(html_content):
    soup = BeautifulSoup(html_content, "html.parser")

    # Title, brand and URL
    title_element = soup.select_one("h3.kUekI a")

    title = None
    brand = None
    product_url = None

    if title_element:
        title = title_element.get_text(" ", strip=True)

        brand_element = title_element.select_one("strong")

        if brand_element:
            brand = brand_element.get_text(" ", strip=True)
        elif title:
            brand = " ".join(title.split()[:2])

        href = title_element.get("href")
        if href:
            product_url = urljoin(BASE_URL, href)

    # Image
    image_element = soup.select_one("div.EIYyb img")
    image_url = None

    if image_element:
        src = (
            image_element.get("src")
            or image_element.get("data-src")
        )
        if src:
            image_url = urljoin(BASE_URL, src)

    # Price: first USD amount, converted to PKR
    price_element = soup.select_one("span.RiDQN")

    if not price_element:
        price_element = soup.select_one("span.aLjFr")

    price_text = (
        price_element.get_text(" ", strip=True)
        if price_element else None
    )

    price = convert_price_to_pkr(price_text)

    # Rating
    rating = None
    rating_element = soup.select_one("span.W54DQ")

    if rating_element:
        try:
            rating = float(
                rating_element.get_text(strip=True)
            )
        except ValueError:
            pass

    # Reviews
    reviews_count = None
    reviews_element = soup.select_one("span.WiVKb")

    if reviews_element:
        match = re.search(
            r"[\d,]+",
            reviews_element.get_text(strip=True)
        )

        if match:
            reviews_count = int(
                match.group().replace(",", "")
            )

    # No availability status in the supplied card
    availability = "available"

    return {
        "store": "Nordstrom",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": rating,
        "reviews_count": reviews_count,
        "product_url": product_url,
        "image_url": image_url,
        "availability": availability
    }


def parse_nordstrom_products(html_cards):
    products = []
    seen_urls = set()

    for html in html_cards:
        try:
            product = parse_product(html)

            if not all([
                product["title"],
                product["price"] is not None,
                product["product_url"],
                product["image_url"]
            ]):
                continue

            if product["product_url"] in seen_urls:
                continue

            seen_urls.add(product["product_url"])
            products.append(product)

        except Exception as error:
            print("[NORDSTROM] Parser error:", error)

    print(f"[NORDSTROM] Parsed {len(products)} products")
    return products
