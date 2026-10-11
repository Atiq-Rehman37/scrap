
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup


BASE_URL = "https://laam.com"


def parse_laam_product(html):

    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")

    # Product image and title
    image = soup.select_one(
        ".product_card .image-box img"
    )

    title = (
        image.get("alt", "").strip()
        if image else None
    )

    image_url = (
        image.get("src")
        if image else None
    )

    # Brand
    brand_element = soup.select_one(
        ".product_card .gap-xs.flex-nowrap p.text-gray-800"
    )

    brand = (
        brand_element.get_text(strip=True)
        if brand_element else None
    )

    # Price
    price = None

    price_element = soup.select_one(
        ".product_card .display-price"
    )

    if price_element:
        price_text = price_element.get_text(
            " ",
            strip=True
        )

        price_match = re.search(
            r"[\d,]+(?:\.\d+)?",
            price_text
        )

        if price_match:
            price = float(
                price_match.group().replace(",", "")
            )

    # Rating and reviews
    rating = None
    reviews_count = None

    rating_element = soup.select_one(
        '[data-testid="product-rating-chip"]'
    )

    if rating_element:
        rating_text = rating_element.get_text(
            " ",
            strip=True
        )

        rating_match = re.search(
            r"(\d+(?:\.\d+)?)\s*\(([\d,]+)\)",
            rating_text
        )

        if rating_match:
            rating = float(
                rating_match.group(1)
            )

            reviews_count = int(
                rating_match.group(2).replace(",", "")
            )

    # Product URL
    product_url = None

    link = soup.select_one(
        "a.w-full[href]"
    )

    if link:
        product_url = urljoin(
            BASE_URL,
            link.get("href")
        )

    return {
        "store": "LAAM",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": rating,
        "reviews_count": reviews_count,
        "availability": "available",
        "image_url": image_url,
        "product_url": product_url,
    }


def parse_laam_products(html_cards):

    products = []

    for html in html_cards:

        product = parse_laam_product(html)

        if not product:
            continue

        if (
            product["title"]
            and product["price"] is not None
            and product["product_url"]
        ):
            products.append(product)

    return products
