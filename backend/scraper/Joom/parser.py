
import re
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import urljoin

from bs4 import BeautifulSoup


BASE_URL = "https://www.joom.com"

# Temporary test rate; replace with a live rate later.
USD_TO_PKR = Decimal("280")


def get_text(element):
    return element.get_text(" ", strip=True) if element else None


def convert_price_to_pkr(text):
    if not text:
        return None

    match = re.search(r"\$\s*([\d,]+(?:\.\d+)?)", text)

    if not match:
        return None

    usd = Decimal(match.group(1).replace(",", ""))

    return int(
        (usd * USD_TO_PKR).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
    )


def parse_count(text):
    if not text:
        return None

    match = re.search(
        r"([\d,.]+)\s*([kKmM]?)\+?",
        text
    )

    if not match:
        return None

    number = Decimal(match.group(1).replace(",", ""))
    suffix = match.group(2).lower()

    if suffix == "k":
        number *= 1000
    elif suffix == "m":
        number *= 1000000

    return int(number)


def parse_joom_card(card):
    title = get_text(
        card.select_one('h2[class*="productName___"]')
    )

    price_element = card.select_one(
        '[class*="pricesRegularValue___"]'
    )

    price = convert_price_to_pkr(
        get_text(price_element)
    )

    image = card.select_one(
        'img[class*="galleryImage___"]'
    )

    image_url = image.get("src") if image else None

    product_url = urljoin(
        BASE_URL,
        card.get("href", "")
    )

    rating = None
    reviews_count = None
    brand = None

    badges = card.select(
        'li[class*="badge___"]'
    )

    for badge in badges:
        badge_title = get_text(
            badge.select_one(
                '[class*="badgeTitle___"]'
            )
        )

        badge_subtitle = get_text(
            badge.select_one(
                '[class*="badgeSubtitle___"]'
            )
        )

        if not badge_title:
            continue

        # Extract rating and reviews count
        if badge_subtitle:
            try:
                value = float(badge_title)

                if 0 <= value <= 5:
                    rating = value
                    reviews_count = parse_count(
                        badge_subtitle
                    )
                    continue

            except ValueError:
                pass

        # Extract brand from Joom brand badge
        brand_icon = badge.select_one(
            'img[src*="iconBadge/brand"]'
        )

        if brand_icon:
            brand = badge_title

    # NEW: Fallback brand extraction from title
    # Use first two words if no brand badge exists.
    if not brand and title:
        brand = " ".join(title.split()[:2])

    return {
        "store": "Joom",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": rating,
        "reviews_count": reviews_count,
        "product_url": product_url,
        "image_url": image_url,
        "availability": "available"
    }


def parse_joom_products(html_cards):
    products = []
    seen_urls = set()

    for html in html_cards:
        soup = BeautifulSoup(html, "html.parser")

        cards = soup.select(
            'a[class*="productInner___"]'
        )

        for card in cards:
            try:
                product = parse_joom_card(card)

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

            except Exception as error:
                print("[JOOM] Parser error:", error)

    print("[JOOM] Parsed:", len(products))
    return products
