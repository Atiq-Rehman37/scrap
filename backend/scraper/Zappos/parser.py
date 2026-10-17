
import re
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import urljoin

from bs4 import BeautifulSoup


BASE_URL = "https://www.zappos.com"
USD_TO_PKR = Decimal("280")


def get_text(element):
    return element.get_text(" ", strip=True) if element else None


def convert_price_to_pkr(text):
    if not text:
        return None

    match = re.search(
        r"\$\s*([\d,]+(?:\.\d+)?)",
        text
    )

    if not match:
        return None

    usd = Decimal(match.group(1).replace(",", ""))

    return int(
        (usd * USD_TO_PKR).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
    )


def get_reviews_count(card):
    element = card.select_one('[aria-label*="review"]')

    if not element:
        return None

    label = element.get("aria-label", "")

    match = re.search(
        r"([\d,]+)\s+reviews?",
        label,
        re.IGNORECASE
    )

    if not match:
        return None

    return int(match.group(1).replace(",", ""))


def get_rating(card):
    element = card.select_one("[data-star-rating]")

    if not element:
        return None

    value = element.get("data-star-rating")

    try:
        rating = float(value)
        return rating if 0 <= rating <= 5 else None

    except (ValueError, TypeError):
        return None


def parse_zappos_card(card):
    brand = get_text(
        card.select_one("dd.Kz-z")
    )

    name = get_text(
        card.select_one("dd.Lz-z")
    )

    if brand and name:
        title = f"{brand} {name}"
    else:
        title = name or brand

    price = convert_price_to_pkr(
        get_text(card.select_one("dd.kX-z"))
    )

    image = card.select_one("figure img")

    image_url = None

    if image:
        image_src = (
            image.get("src")
            or image.get("data-src")
        )

        if image_src:
            image_url = urljoin(BASE_URL, image_src)

    link = card.select_one("a.Jz-z[href]")

    if not link:
        link = card.select_one('a[href*="/product/"]')

    product_url = (
        urljoin(BASE_URL, link.get("href"))
        if link and link.get("href")
        else None
    )

    return {
        "store": "Zappos",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": get_rating(card),
        "reviews_count": get_reviews_count(card),
        "product_url": product_url,
        "image_url": image_url,
        "availability": "available"
    }


def parse_zappos_products(html_cards):
    products = []
    seen_urls = set()

    for html in html_cards:
        try:
            soup = BeautifulSoup(html, "html.parser")

            cards = soup.select(
                "article[data-style-id]"
            )

            for card in cards:
                product = parse_zappos_card(card)

                if not all([
                    product["title"],
                    product["price"] is not None,
                    product["product_url"],
                    product["image_url"]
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
