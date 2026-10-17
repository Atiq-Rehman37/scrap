
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re


BASE_URL = "https://www.amazon.sg"
USD_TO_PKR = 277.27


def parse_product(html_content):
    soup = BeautifulSoup(html_content, "html.parser")

    title_elements = soup.select("h2 span")

    title = " ".join(
        element.get_text(" ", strip=True)
        for element in title_elements
    ) or None

    brand = " ".join(title.split()[:2]) if title else None

    link_element = soup.select_one(
        '[data-cy="title-recipe"] a[href*="/dp/"]'
    )

    if not link_element:
        link_element = soup.select_one('a[href*="/dp/"]')

    product_link = (
        urljoin(BASE_URL, link_element["href"])
        if link_element and link_element.get("href")
        else None
    )

    price_parent = soup.select_one(
        "div.a-row.a-size-base.a-color-secondary"
    )

    price_element = (
        price_parent.select_one("span.a-color-base")
        if price_parent
        else None
    )

    if not price_element:
        price_element = soup.select_one(
            "span.a-price span.a-offscreen"
        )

    price = (
        price_element.get_text(" ", strip=True)
        if price_element
        else None
    )

    if price:
        price_number = re.sub(r"[^0-9.]", "", price)

        if price_number:
            price = f"PKR {round(float(price_number) * USD_TO_PKR, 2)}"

    image_element = soup.select_one("img.s-image")

    product_image = (
        image_element.get("src")
        if image_element
        else None
    )

    rating = None
    rating_element = soup.select_one("span.a-icon-alt")

    if rating_element:
        rating_match = re.search(
            r"\d+(?:\.\d+)?",
            rating_element.get_text(" ", strip=True)
        )

        if rating_match:
            rating = rating_match.group()

    reviews = None

    review_element = soup.select_one(
        'a[href*="#customerReviews"] span'
    )

    if not review_element:
        review_element = soup.select_one("span.a-size-mini")

    if review_element:
        reviews = review_element.get_text(" ", strip=True)

    return {
        "store": "Amazon",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": rating,
        "reviews_count": reviews,
        "product_url": product_link,
        "image_url": product_image,
        "availability": "available"
    }
