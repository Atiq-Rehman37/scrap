
import re
from decimal import Decimal, InvalidOperation
from urllib.parse import urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup


BASE_URL = "https://www.aliexpress.com"

CARD_SELECTOR = (
    'a.search-card-item[href*="/item/"], '
    'a[class*="cards--card--"][href*="/item/"]'
)

KNOWN_BRANDS = [
    "Samsung", "Xiaomi", "Huawei", "Lenovo",
    "Amazfit", "Haylou", "Zeblaze", "LOKMAT",
    "Senbono", "Kieslect", "COLMI", "KOSPET",
    "LIGE", "SKMEI", "NORTH EDGE",
    "BlitzWolf", "Baseus", "UGREEN",
    "QCY", "Mibro", "OnePlus", "Realme",
    "Apple", "Honor", "Garmin", "Fitbit",
    "Blackview", "LEMFO", "LAXASFIT",
    "DAORKOW", "TANK", "OLEVS"
]


# ------------------------------------------
# Helpers
# ------------------------------------------

def get_text(element):
    return (
        element.get_text(" ", strip=True)
        if element else None
    )


def clean_url(href):
    if not href:
        return None

    parts = urlsplit(urljoin(BASE_URL, href))

    if (
        parts.hostname not in
        ("www.aliexpress.com", "aliexpress.com")
        or not re.fullmatch(
            r"/item/\d+\.html",
            parts.path
        )
    ):
        return None

    return urlunsplit((
        "https",
        parts.netloc,
        parts.path,
        "",
        ""
    ))


# ------------------------------------------
# Title and brand
# ------------------------------------------

def extract_title(card):
    element = card.select_one(
        'h3[class*="titleText"], h3'
    )

    if element:
        return get_text(element)

    image = card.select_one("img[alt]")
    return image.get("alt") if image else None


def extract_brand(card, title):
    if not title:
        return None

    element = card.select_one(
        '[itemprop="brand"], [class*="brandName"]'
    )

    if element:
        brand = get_text(element)
        if brand:
            return brand

    for brand in sorted(
        KNOWN_BRANDS,
        key=len,
        reverse=True
    ):
        pattern = (
            r"(?<![A-Za-z0-9])"
            + re.escape(brand)
            + r"(?![A-Za-z0-9])"
        )

        if re.search(
            pattern,
            title,
            re.IGNORECASE
        ):
            return brand

    skip_words = {
        "new", "for", "smart", "smartwatch",
        "watch", "men", "women", "2024",
        "2025", "2026", "sports", "military",
        "outdoor", "original", "with",
        "the", "ultra", "android", "ios",
        "bluetooth", "fitness", "heart",
        "health", "monitor", "gps",
        "amoled", "waterproof", "calling",
        "call", "screen"
    }

    for word in title.split()[:5]:
        word = re.sub(
            r"[^A-Za-z0-9-]",
            "",
            word
        )

        if (
            len(word) >= 3
            and word.lower() not in skip_words
            and not word.isdigit()
        ):
            return word

    return None


# ------------------------------------------
# Price (PKR)
# ------------------------------------------

def extract_price(card):
    selectors = [
        '[class*="us--price--"]',
        '[class*="price-sale"]',
        '[class*="price--current"]'
    ]

    for selector in selectors:
        element = card.select_one(selector)

        if not element:
            continue

        values = [
            element.get("aria-label"),
            element.get("title"),
            element.get_text("", strip=True)
        ]

        for value in values:
            if not value:
                continue

            match = re.search(
                r"(?:Rs\.?|PKR)\s*"
                r"([\d,]+(?:\.\d{1,2})?)",
                value,
                re.IGNORECASE
            )

            if not match:
                continue

            try:
                price = Decimal(
                    match.group(1).replace(",", "")
                )

                if price > 0:
                    return float(price)

            except InvalidOperation:
                continue

    return None


# ------------------------------------------
# Rating and reviews
# ------------------------------------------

def extract_rating(card):
    element = card.select_one(
        '[class*="starRating"]'
    )

    if not element:
        return None

    try:
        rating = float(get_text(element))
        return rating if 0 <= rating <= 5 else None
    except (TypeError, ValueError):
        return None


def extract_actual_reviews_count(card):
    element = card.select_one(
        '[itemprop="reviewCount"], '
        '[class*="reviewCount"], '
        '[class*="reviewsCount"]'
    )

    if not element:
        return None

    text = (
        element.get("content")
        or element.get("aria-label")
        or get_text(element)
    )

    if not text:
        return None

    match = re.search(
        r"([\d,]+)\s*reviews?",
        text,
        re.IGNORECASE
    )

    if match:
        return int(
            match.group(1).replace(",", "")
        )

    if re.fullmatch(r"[\d,]+", text):
        return int(text.replace(",", ""))

    return None


def extract_sold_count(card):
    elements = card.select(
        '[class*="us--trade--"], '
        '[class*="trade--"], '
        '[class*="sold"]'
    )

    for element in elements:
        text = get_text(element)

        if not text:
            continue

        match = re.search(
            r"([\d,.]+)\s*([KkMm]?)\s*sold",
            text,
            re.IGNORECASE
        )

        if not match:
            continue

        number = float(
            match.group(1).replace(",", "")
        )

        multiplier = {
            "": 1,
            "k": 1000,
            "m": 1000000
        }

        return int(
            number * multiplier[match.group(2).lower()]
        )

    return None


# ------------------------------------------
# Image and product URL
# ------------------------------------------

def extract_image(card):
    image = card.select_one(
        'img[class*="images--item--"], img[alt]'
    )

    if not image:
        return None

    src = (
        image.get("src")
        or image.get("data-src")
        or image.get("data-original")
    )

    return urljoin(BASE_URL, src) if src else None


def extract_product_url(card):
    if card.name == "a":
        href = card.get("href")

        if href and "/item/" in href:
            return clean_url(href)

    element = card.select_one('a[href*="/item/"]')

    return (
        clean_url(element.get("href"))
        if element else None
    )


# ------------------------------------------
# Parse single product
# ------------------------------------------

def parse_product(card):
    title = extract_title(card)
    actual_reviews = extract_actual_reviews_count(card)
    sold_count = extract_sold_count(card)

    return {
        "store": "AliExpress",
        "title": title,
        "brand": extract_brand(card, title),
        "price": extract_price(card),
        "rating": extract_rating(card),

        # Temporary compatibility with controller.
        "reviews_count": (
            actual_reviews
            if actual_reviews is not None
            else sold_count
        ),

        "actual_reviews_count": actual_reviews,
        "sold_count": sold_count,
        "reviews_count_source": (
            "actual_reviews"
            if actual_reviews is not None
            else (
                "sold_count_proxy"
                if sold_count is not None
                else None
            )
        ),

        "product_url": extract_product_url(card),
        "image_url": extract_image(card),

        # Placeholder, not verified stock status.
        "availability": "available"
    }


# ------------------------------------------
# Parse all products
# ------------------------------------------

def parse_aliexpress_products(html_cards):
    products = []
    seen_urls = set()

    for html in html_cards:
        try:
            soup = BeautifulSoup(
                html,
                "html.parser"
            )

            card = soup.find()

            if not card:
                continue

            if (
                card.name != "a"
                or "/item/" not in card.get("href", "")
            ):
                card = soup.select_one(CARD_SELECTOR)

            if not card:
                continue

            product = parse_product(card)
            url = product["product_url"]

            if url in seen_urls:
                continue

            if url:
                seen_urls.add(url)

            products.append(product)

        except Exception as error:
            print(
                "[ALIEXPRESS PARSER] "
                f"Parsing error: {error}"
            )

    print(
        "[ALIEXPRESS PARSER] "
        f"Products parsed: {len(products)}"
    )

    return products
