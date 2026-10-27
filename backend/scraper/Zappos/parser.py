
import os
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from urllib.parse import urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup


BASE_URL = "https://www.zappos.com"

# Development exchange rate.
# Set USD_TO_PKR in your environment when updated.
USD_TO_PKR = Decimal(
    os.getenv("USD_TO_PKR", "280")
)


def get_text(element):
    if element is None:
        return None

    text = element.get_text(" ", strip=True)
    return re.sub(r"\s+", " ", text).strip() or None


def get_first_text(card, selectors):
    for selector in selectors:
        element = card.select_one(selector)

        text = get_text(element)

        if text:
            return text

    return None


def clean_url(href):
    if not href:
        return None

    full_url = urljoin(BASE_URL, href)
    parts = urlsplit(full_url)

    if parts.scheme not in ("http", "https"):
        return None

    if parts.hostname not in (
        "zappos.com",
        "www.zappos.com"
    ):
        return None

    return urlunsplit((
        parts.scheme,
        parts.netloc,
        parts.path,
        "",
        ""
    ))


# ==========================================
# TITLE AND BRAND
# ==========================================

def extract_title_and_brand(card):
    brand = get_first_text(card, [
        "dd.Kz-z",
        '[itemprop="brand"]',
        '[data-testid="brand"]',
        'a[href*="/brand/"]',
    ])

    name = get_first_text(card, [
        "dd.Lz-z",
        '[itemprop="name"]',
        '[data-testid="product-name"]',
        "h2",
        "h3",
    ])

    if not name:
        for image in card.select("img"):
            alt = image.get("alt", "").strip()

            if alt:
                name = alt
                break

    if brand and name:
        if name.lower().startswith(brand.lower()):
            title = name
        else:
            title = f"{brand} {name}"
    else:
        title = name or brand

    if not brand and title:
        brand = " ".join(title.split()[:2])

    return title, brand


# ==========================================
# PRICE
# ==========================================

def convert_price_to_pkr(text):
    if not text:
        return None

    match = re.search(
        r"(?:US\s*)?\$\s*"
        r"([\d,]+(?:\.\d{1,2})?)",
        str(text),
        re.IGNORECASE
    )

    if not match:
        return None

    try:
        usd = Decimal(
            match.group(1).replace(",", "")
        )

        if usd <= 0:
            return None

        pkr = usd * USD_TO_PKR

        return float(
            pkr.quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )
        )

    except InvalidOperation:
        return None


def extract_price(card):
    selectors = [
        "dd.kX-z",
        '[data-testid="price"]',
        '[itemprop="price"]',
        '[class*="price"]',
    ]

    for selector in selectors:
        for element in card.select(selector):
            candidates = [
                element.get("content"),
                element.get("aria-label"),
                get_text(element)
            ]

            for candidate in candidates:
                price = convert_price_to_pkr(candidate)

                if price is not None:
                    return price

    # Fallback: explicit dollar amount in card text.
    return convert_price_to_pkr(
        get_text(card)
    )


# ==========================================
# RATING
# ==========================================

def parse_rating(text):
    if not text:
        return None

    text = str(text).strip()

    patterns = [
        r"([0-5](?:\.\d+)?)\s*out of\s*5",
        r"([0-5](?:\.\d+)?)\s*/\s*5",
        r"rated\s*([0-5](?:\.\d+)?)",
        r"^([0-5](?:\.\d+)?)$",
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:
            rating = float(match.group(1))

            if 0 <= rating <= 5:
                return rating

    return None


def extract_rating(card):
    selectors = [
        "[data-star-rating]",
        '[itemprop="ratingValue"]',
        '[aria-label*="out of 5"]',
        '[title*="out of 5"]',
    ]

    for selector in selectors:
        for element in card.select(selector):
            candidates = [
                element.get("data-star-rating"),
                element.get("content"),
                element.get("aria-label"),
                element.get("title"),
                get_text(element)
            ]

            for candidate in candidates:
                rating = parse_rating(candidate)

                if rating is not None:
                    return rating

    return None


# ==========================================
# REVIEWS
# ==========================================

def extract_reviews(card):
    selectors = [
        '[aria-label*="review"]',
        '[itemprop="reviewCount"]',
        '[data-testid="review-count"]',
    ]

    for selector in selectors:
        for element in card.select(selector):
            candidates = [
                element.get("aria-label"),
                element.get("content"),
                get_text(element)
            ]

            for candidate in candidates:
                if not candidate:
                    continue

                text = str(candidate).strip()

                match = re.search(
                    r"([\d,]+)\s+reviews?",
                    text,
                    re.IGNORECASE
                )

                if not match:
                    match = re.fullmatch(
                        r"\(?([\d,]+)\)?",
                        text
                    )

                if match:
                    return int(
                        match.group(1).replace(",", "")
                    )

    return None


# ==========================================
# PRODUCT URL
# ==========================================

def extract_product_url(card):
    selectors = [
        "a.Jz-z[href]",
        'a[href*="/product/"]',
        'a[href*="/p/"]',
        'a[href*="/"]',
    ]

    for selector in selectors:
        for link in card.select(selector):
            href = link.get("href")

            if not href:
                continue

            url = clean_url(href)

            if not url:
                continue

            path = urlsplit(url).path

            if (
                "/product/" in path
                or re.search(r"/p/\d+", path)
            ):
                return url

    return None


# ==========================================
# IMAGE
# ==========================================

def extract_image(card):
    image = card.select_one(
        "figure img, img"
    )

    if not image:
        return None

    src = (
        image.get("src")
        or image.get("data-src")
        or image.get("data-original")
    )

    if not src:
        srcset = (
            image.get("srcset")
            or image.get("data-srcset")
        )

        if srcset:
            src = (
                srcset.split(",")[0]
                .strip()
                .split(" ")[0]
            )

    if not src:
        return None

    return urljoin(BASE_URL, src)


# ==========================================
# MAIN PRODUCT PARSER
# ==========================================

def parse_zappos_card(card):
    title, brand = extract_title_and_brand(card)

    return {
        "store": "Zappos",
        "title": title,
        "brand": brand,
        "price": extract_price(card),
        "rating": extract_rating(card),
        "reviews_count": extract_reviews(card),
        "product_url": extract_product_url(card),
        "image_url": extract_image(card),
        "availability": "available"
    }


def parse_zappos_products(html_cards):
    products = []
    seen_urls = set()
    rejected = 0

    for index, html in enumerate(html_cards):
        try:
            soup = BeautifulSoup(
                html,
                "html.parser"
            )

            cards = soup.select(
                "article[data-style-id]"
            )

            # Accept a card if the supplied HTML
            # is already the article itself.
            if not cards:
                card = soup.find(
                    "article",
                    attrs={"data-style-id": True}
                )

                if card:
                    cards = [card]

            for card in cards:
                product = parse_zappos_card(card)

                missing = [
                    field for field in (
                        "title",
                        "brand",
                        "price",
                        "product_url",
                        "image_url"
                    )
                    if product.get(field) is None
                ]

                if missing:
                    rejected += 1

                    if rejected <= 3:
                        print(
                            "[ZAPPOS PARSER] "
                            f"Card {index}: "
                            f"missing {missing}"
                        )

                        print(
                            "[ZAPPOS PARSER] "
                            f"Extracted: {product}"
                        )

                    continue

                url = product["product_url"]

                if url in seen_urls:
                    continue

                seen_urls.add(url)
                products.append(product)

        except Exception as error:
            print(
                "[ZAPPOS PARSER] "
                f"Card {index} error: {error}"
            )

    print(
        "[ZAPPOS PARSER] "
        f"Parsed={len(products)}, "
        f"Rejected={rejected}"
    )

    return products
