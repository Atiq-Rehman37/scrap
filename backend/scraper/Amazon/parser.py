
import os
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup


# ==========================================
# CONFIGURATION
# ==========================================

BASE_URL = "https://www.amazon.sg"

# Development fallback only.
# Configure a verified SGD-to-PKR rate.
SGD_TO_PKR = Decimal(
    os.getenv("SGD_TO_PKR", "220")
)


# ==========================================
# GENERAL HELPERS
# ==========================================

def get_text(element):
    if element is None:
        return None

    return element.get_text(" ", strip=True)


def clean_amazon_url(href):
    if not href:
        return None

    full_url = urljoin(BASE_URL, href)
    parts = urlsplit(full_url)

    # Keep the Amazon product ASIN.
    # Remove search and tracking parameters.
    match = re.search(
        r"/(?:dp|gp/product)/([A-Z0-9]{10})(?:/|$)",
        parts.path,
        re.IGNORECASE
    )

    if not match:
        return None

    asin = match.group(1).upper()

    return f"{BASE_URL}/dp/{asin}"


# ==========================================
# PRODUCT TITLE
# ==========================================

def extract_title(soup):
    # This is the original extraction approach
    # that returned full titles in earlier tests.
    title_elements = soup.select("h2 span")

    title_parts = [
        element.get_text(" ", strip=True)
        for element in title_elements
        if element.get_text(" ", strip=True)
    ]

    title = " ".join(title_parts)

    title = re.sub(
        r"\s+",
        " ",
        title
    ).strip()

    return title or None


# ==========================================
# PRODUCT BRAND
# ==========================================

def extract_brand(title):
    if not title:
        return None

    # Temporary fallback:
    # first two words of the product title.
    words = title.split()

    if not words:
        return None

    return " ".join(words[:2])


# ==========================================
# PRICE EXTRACTION
# ==========================================

def parse_money(text):
    if not text:
        return None

    text = str(text).strip()

    # Only extract prices explicitly
    # identified as Singapore dollars.
    match = re.search(
        r"(?:S\$|SGD)\s*"
        r"([\d,]+(?:\.\d{1,2})?)",
        text,
        re.IGNORECASE
    )

    if not match:
        return None

    try:
        amount = Decimal(
            match.group(1).replace(",", "")
        )

        if amount <= 0:
            return None

        return amount

    except InvalidOperation:
        return None


def convert_price_to_pkr(sgd_amount):
    if sgd_amount is None:
        return None

    converted = sgd_amount * SGD_TO_PKR

    return float(
        converted.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
    )


def extract_price(soup):
    # 1. Standard Amazon price containers.
    selectors = [
        ".a-price:not(.a-text-price) .a-offscreen",
        '[data-cy="price-recipe"] .a-offscreen',
        "span.a-price .a-offscreen"
    ]

    for selector in selectors:
        for element in soup.select(selector):
            amount = parse_money(
                get_text(element)
            )

            if amount is not None:
                return convert_price_to_pkr(amount)

    # 2. Price stored in aria-label.
    for element in soup.select(
        '[aria-label*="S$"], '
        '[aria-label*="SGD"]'
    ):
        amount = parse_money(
            element.get("aria-label")
        )

        if amount is not None:
            return convert_price_to_pkr(amount)

    # 3. Secondary price information.
    price_parent = soup.select_one(
        "div.a-row.a-size-base.a-color-secondary"
    )

    if price_parent:
        for element in price_parent.select(
            "span.a-color-base"
        ):
            amount = parse_money(
                get_text(element)
            )

            if amount is not None:
                return convert_price_to_pkr(amount)

    # 4. Prices separated into whole
    # and fractional components.
    for price_element in soup.select(".a-price"):
        whole = price_element.select_one(
            ".a-price-whole"
        )

        fraction = price_element.select_one(
            ".a-price-fraction"
        )

        symbol = price_element.select_one(
            ".a-price-symbol"
        )

        if not whole or not symbol:
            continue

        if get_text(symbol) not in ("S$", "SGD"):
            continue

        whole_text = re.sub(
            r"[^\d]",
            "",
            get_text(whole) or ""
        )

        fraction_text = re.sub(
            r"[^\d]",
            "",
            get_text(fraction) or ""
        )

        if not whole_text:
            continue

        price_text = (
            f"S${whole_text}."
            f"{fraction_text or '00'}"
        )

        amount = parse_money(price_text)

        if amount is not None:
            return convert_price_to_pkr(amount)

    # Missing prices are never invented.
    return None


# ==========================================
# RATING EXTRACTION
# ==========================================

def extract_rating(soup):
    selectors = [
        "span.a-icon-alt",
        '[aria-label*="out of 5 stars"]'
    ]

    for selector in selectors:
        for element in soup.select(selector):
            text = (
                element.get("aria-label")
                or get_text(element)
                or ""
            )

            match = re.search(
                r"(?<!\d)([0-5](?:\.\d+)?)(?!\d)",
                text
            )

            if match:
                rating = float(match.group(1))

                if 0 <= rating <= 5:
                    return rating

    return None


# ==========================================
# REVIEWS EXTRACTION
# ==========================================

def extract_reviews(soup):
    selectors = [
        'a[href*="#customerReviews"] span',
        'a[href*="customerReviews"] span',
        "span.a-size-base.s-underline-text"
    ]

    for selector in selectors:
        for element in soup.select(selector):
            text = get_text(element)

            if not text:
                continue

            text = text.strip()

            # Supported formats:
            # 101
            # (101)
            # 1,234
            # (2.6K)
            # 1.1M
            match = re.fullmatch(
                r"\(?\s*"
                r"(\d[\d,]*(?:\.\d+)?)"
                r"\s*([KkMm]?)"
                r"\s*\)?",
                text
            )

            if match:
                return text

    return None


# ==========================================
# PRODUCT IMAGE
# ==========================================

def extract_image(soup):
    image = soup.select_one("img.s-image")

    if not image:
        return None

    image_url = (
        image.get("src")
        or image.get("data-src")
    )

    if not image_url:
        return None

    return urljoin(BASE_URL, image_url)


# ==========================================
# MAIN AMAZON PARSER
# ==========================================

def parse_product(html_content):
    soup = BeautifulSoup(
        html_content,
        "html.parser"
    )

    title = extract_title(soup)
    brand = extract_brand(title)

    # Find product link.
    link_element = (
        soup.select_one(
            '[data-cy="title-recipe"] a[href*="/dp/"]'
        )
        or soup.select_one(
            'a[href*="/dp/"]'
        )
        or soup.select_one(
            'a[href*="/gp/product/"]'
        )
    )

    product_url = clean_amazon_url(
        link_element.get("href")
        if link_element else None
    )

    # Extract all product fields.
    price = extract_price(soup)
    rating = extract_rating(soup)
    reviews_count = extract_reviews(soup)
    image_url = extract_image(soup)

    return {
        "store": "Amazon",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": rating,
        "reviews_count": reviews_count,
        "product_url": product_url,
        "image_url": image_url,
        "availability": "available"
    }
