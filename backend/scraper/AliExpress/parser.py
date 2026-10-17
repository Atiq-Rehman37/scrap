
import re
from urllib.parse import urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup


BASE_URL = "https://www.aliexpress.com"


def parse_product(html_content):
    soup = BeautifulSoup(html_content, "html.parser")

    title_element = soup.select_one('h3[class*="titleText"]')
    title = (
        title_element.get_text(" ", strip=True)
        if title_element else None
    )

    brand = " ".join(title.split()[:2]) if title else None

    link_element = soup.select_one('a[href*="/item/"]')
    product_link = None

    if not link_element and soup.name == "a":
        link_element = soup

    if not link_element:
        link_element = soup.select_one("a.search-card-item")

    if link_element and link_element.get("href"):
        url = urljoin(BASE_URL, link_element["href"])
        parts = urlsplit(url)

        product_link = urlunsplit((
            parts.scheme,
            parts.netloc,
            parts.path,
            "",
            ""
        ))

    price_element = soup.select_one('[class*="us--price--"]')
    price = None

    if price_element:
        price = (
            price_element.get("aria-label")
            or price_element.get_text("", strip=True)
        )

    image_element = soup.select_one(
        'img[class*="images--item--"]'
    )

    product_image = None

    if image_element:
        image_src = (
            image_element.get("src")
            or image_element.get("data-src")
        )

        if image_src:
            product_image = urljoin(BASE_URL, image_src)

    rating = None

    rating_element = (
        soup.select_one(".us--starRating--ebGM4Ii")
        or soup.select_one('[class*="us--starRating--"]')
        or soup.select_one('[class*="mix--starRating--"]')
    )

    if rating_element:
        rating_text = rating_element.get_text(" ", strip=True)
        match = re.search(
            r"\b[0-5](?:\.\d+)?\b",
            rating_text
        )

        if match:
            rating = float(match.group())

    reviews = None

    sold_element = (
        soup.select_one(".us--trade--1lEAXth")
        or soup.select_one('[class*="us--trade--"]')
        or soup.select_one('[class*="mix--trade--"]')
    )

    if sold_element:
        sold_text = sold_element.get_text(" ", strip=True)

        match = re.search(
            r"([\d,]+(?:\.\d+)?\s*[KkMm]?)\s*\+?\s*sold",
            sold_text,
            re.IGNORECASE
        )

        if match:
            value = (
                match.group(1)
                .replace(",", "")
                .replace(" ", "")
            )

            multiplier = 1

            if value.lower().endswith("k"):
                multiplier = 1000
                value = value[:-1]

            elif value.lower().endswith("m"):
                multiplier = 1000000
                value = value[:-1]

            reviews = int(float(value) * multiplier)

    return {
        "store": "AliExpress",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": rating,
        "reviews_count": reviews,
        "product_url": product_link,
        "image_url": product_image,
        "availability": "available"
    }


def parse_aliexpress_products(html_cards):
    products = []
    seen_urls = set()

    for html in html_cards:
        try:
            product = parse_product(html)

            if not all([
                product["title"],
                product["price"],
                product["image_url"],
                product["product_url"]
            ]):
                continue

            url = product["product_url"]

            if url in seen_urls:
                continue

            seen_urls.add(url)
            products.append(product)

        except Exception:
            continue

    return products
