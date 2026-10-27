
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from urllib.parse import urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup


BASE_URL = "https://www.banggood.com"

# Temporary conversion rate for testing.
# Confirm that Banggood is displaying GBP.
GBP_TO_PKR = Decimal("375")


# ==========================================
# PRODUCT URL
# ==========================================

def clean_product_url(url):
    if not url:
        return None

    parts = urlsplit(urljoin(BASE_URL, url))

    if parts.scheme not in ("http", "https"):
        return None

    if parts.hostname not in (
        "banggood.com",
        "www.banggood.com"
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
# BRAND EXTRACTION
# ==========================================

KNOWN_BRANDS = [
    "DT NO.I",
    "BlitzWolf",
    "MACHENIKE",
    "LINWEAR",
    "SENBONO",
    "LOKMAT",
    "Zeblaze",
    "HAYLOU",
    "Xiaomi",
    "Lenovo",
    "ASUS",
    "Acer",
    "Dell",
    "Baseus",
    "UGREEN",
    "Teclast",
    "CHUWI",
    "Ninkear",
    "INCERUN",
    "HP",
]


def extract_brand(title):
    if not title:
        return None

    normalized_title = re.sub(
        r"\s+",
        " ",
        title
    ).strip()

    for brand in sorted(
        KNOWN_BRANDS,
        key=len,
        reverse=True
    ):
        pattern = (
            r"(?<![a-zA-Z0-9])"
            + re.escape(brand)
            + r"(?![a-zA-Z0-9])"
        )

        if re.search(
            pattern,
            normalized_title,
            re.IGNORECASE
        ):
            return brand

    # Do not assume model numbers are brands.
    return None


# ==========================================
# PRICE CONVERSION
# ==========================================

def convert_gbp_to_pkr(price_gbp):
    converted = (
        price_gbp * GBP_TO_PKR
    ).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    return float(converted)


# ==========================================
# SINGLE PRODUCT PARSER
# ==========================================

def parse_banggood_card(card):
    title_tag = card.select_one("a.title")

    price_tag = card.select_one(
        "span.price-box span.price"
    )

    if not title_tag or not price_tag:
        return None

    title = title_tag.get_text(
        " ",
        strip=True
    )

    brand = extract_brand(title)

    product_url = clean_product_url(
        title_tag.get("href")
    )

    price_text = price_tag.get_text(
        " ",
        strip=True
    )

    if "£" not in price_text:
        return None

    price_match = re.search(
        r"[\d,]+(?:\.\d+)?",
        price_text
    )

    if not title or not product_url or not price_match:
        return None

    try:
        price_gbp = Decimal(
            price_match.group().replace(",", "")
        )

        price = convert_gbp_to_pkr(
            price_gbp
        )

    except InvalidOperation:
        return None

    # ======================================
    # RATING
    # ======================================

    rating = None

    rating_tag = card.select_one(
        "span.review-text"
    )

    if rating_tag:
        try:
            parsed_rating = float(
                rating_tag.get_text(strip=True)
            )

            if 0 <= parsed_rating <= 5:
                rating = parsed_rating

        except ValueError:
            pass

    # ======================================
    # REVIEWS COUNT
    # ======================================

    reviews_count = 0

    review_tag = card.select_one(
        "a.review"
    )

    if review_tag:
        review_text = review_tag.get_text(
            " ",
            strip=True
        )

        review_match = re.search(
            r"([\d,]+)\s+reviews?",
            review_text,
            re.IGNORECASE
        )

        if review_match:
            reviews_count = int(
                review_match.group(1).replace(",", "")
            )

    # ======================================
    # IMAGE
    # ======================================

    image_url = None

    image_tag = card.select_one(
        "span.img img"
    )

    if image_tag:
        image_src = (
            image_tag.get("data-src")
            or image_tag.get("src")
        )

        if image_src:
            image_url = urljoin(
                BASE_URL,
                image_src
            )

    return {
        "store": "Banggood",
        "title": title,
        "brand": brand,
        "price": price,
        "rating": rating,
        "reviews_count": reviews_count,
        "product_url": product_url,
        "image_url": image_url,
        "availability": "available"
    }


# ==========================================
# MULTIPLE PRODUCT PARSER
# ==========================================

def parse_banggood(html_cards):
    products = []
    seen_urls = set()

    for html in html_cards:
        if not html:
            continue

        soup = BeautifulSoup(
            html,
            "html.parser"
        )

        cards = soup.select("div.p-wrap")

        for card in cards:
            try:
                product = parse_banggood_card(
                    card
                )

                if not product:
                    continue

                url = product["product_url"]

                if url in seen_urls:
                    continue

                seen_urls.add(url)
                products.append(product)

            except (
                ValueError,
                TypeError,
                InvalidOperation
            ) as error:
                print(
                    f"[BANGGOOD PARSER] Error: {error}"
                )

    return products
